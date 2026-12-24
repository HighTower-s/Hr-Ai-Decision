import { useEffect, useRef, useState } from "react";

import { criterionLabel, MATCH_LABELS } from "@/lib/candidates";
import { downloadJson } from "@/lib/downloadJson";
import { openPdf } from "@/lib/openPdf";
import type { AnalysisResult, CriterionScore } from "@/lib/types";
import { Art, Shape } from "./Art";

const MIN_WIDTH = 360;

type Props = {
  file: File;
  result: AnalysisResult;
  width: number;
  onResize: (width: number) => void;
  onClose: () => void;
  onRemove: () => void;
};

export function CandidateDetail({ file, result, width, onResize, onClose, onRemove }: Props) {
  const dialog = useRef<HTMLDialogElement>(null);
  const [showJson, setShowJson] = useState(false);

  useEffect(() => {
    dialog.current?.showModal();
    dialog.current?.querySelector("button")?.focus();
  }, []);

  function resize(newWidth: number) {
    onResize(Math.max(MIN_WIDTH, Math.min(newWidth, document.documentElement.clientWidth)));
  }

  return (
    <dialog
      ref={dialog}
      style={{ width }}
      aria-labelledby="detail-name"
      onClose={onClose}
      onClick={(event) => event.target === event.currentTarget && dialog.current?.close()}
    >
      <div
        className="grip"
        role="separator"
        aria-orientation="vertical"
        aria-label="ปรับความกว้างแผง"
        aria-valuenow={width}
        aria-valuemin={MIN_WIDTH}
        tabIndex={0}
        title="ลากเพื่อขยาย"
        onPointerDown={(event) => event.currentTarget.setPointerCapture(event.pointerId)}
        onPointerMove={(event) => {
          if (event.currentTarget.hasPointerCapture(event.pointerId)) {
            resize(document.documentElement.clientWidth - event.clientX);
          }
        }}
        onKeyDown={(event) => {
          if (event.key === "ArrowLeft") resize(width + 40);
          if (event.key === "ArrowRight") resize(width - 40);
        }}
      />
      <div className="sheet">
        <div className="bar">
          <button type="button" className="btn solid" onClick={() => dialog.current?.close()}>ปิด</button>
          <button type="button" className="btn" onClick={onRemove}>ลบไฟล์นี้</button>
        </div>

        <div className="top">
          <Art matchLevel={result.match_level} criteria={result.breakdown} />
          <div>
            <p className="score">{result.overall_score}</p>
            <p><b>{MATCH_LABELS[result.match_level]}</b></p>
          </div>
        </div>

        <div className="file">
          <h2 id="detail-name">{file.name}</h2>
          <button type="button" className="btn" onClick={() => openPdf(file)}>เปิด PDF</button>
        </div>

        <div className="chips tabs" role="group" aria-label="มุมมอง">
          <button type="button" className="chip" aria-pressed={!showJson} onClick={() => setShowJson(false)}>ดูผล</button>
          <button type="button" className="chip" aria-pressed={showJson} onClick={() => setShowJson(true)}>JSON</button>
        </div>

        {showJson ? <JsonView name={file.name} result={result} /> : <ResultView result={result} />}
      </div>
    </dialog>
  );
}

function JsonView({ name, result }: { name: string; result: AnalysisResult }) {
  const [message, setMessage] = useState("");
  const json = JSON.stringify(result, null, 2);

  async function copy() {
    try {
      await navigator.clipboard.writeText(json);
      setMessage("คัดลอกแล้ว");
    } catch {
      setMessage("คัดลอกไม่ได้ ใช้ปุ่มดาวน์โหลดแทน");
    }
  }

  return (
    <div className="json">
      <div className="json-actions">
        <button type="button" className="btn" onClick={() => downloadJson(name.replace(/\.pdf$/i, "") + ".json", result)}>
          ดาวน์โหลด
        </button>
        <span role="status">{message}</span>
      </div>
      <div className="json-box">
        <button type="button" className="copy" aria-label="คัดลอก JSON" title="คัดลอก JSON" onClick={copy}>
          <svg viewBox="0 0 24 24" aria-hidden="true">
            <rect x="9" y="9" width="11" height="11" rx="2" />
            <path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1" />
          </svg>
        </button>
        <pre>{json}</pre>
      </div>
    </div>
  );
}

function ResultView({ result }: { result: AnalysisResult }) {
  return (
    <>
      <p>{result.summary}</p>

      {result.warnings.length > 0 && (
        <div className="warn">
          <b>⚠ คำเตือน</b>
          {result.warnings.map((warning) => <p key={warning} lang="en">{warning}</p>)}
        </div>
      )}

      <div>{result.breakdown.map((item) => <Criterion key={item.criterion} item={item} />)}</div>

      <div className="cols">
        <TextList title="จุดแข็ง" items={result.strengths} />
        <TextList title="จุดที่ขาด" items={result.gaps} />
        <div>
          <h3>การศึกษา</h3>
          <p>{result.education}</p>
        </div>
      </div>
    </>
  );
}

function Criterion({ item }: { item: CriterionScore }) {
  return (
    <div className="crit">
      <svg viewBox="-26 -26 52 52" aria-hidden="true">
        <Shape criterion={item.criterion} level={4} fill="#ffd66b" />
      </svg>
      <h3>{criterionLabel(item.criterion)}<span>น้ำหนัก {item.weight}%</span></h3>
      <div className="pips" role="img" aria-label={`ระดับ ${item.level} จาก 4`}>
        {[1, 2, 3, 4].map((step) => <i key={step} className={step <= item.level ? "on" : ""} />)}
      </div>
      <p>{item.reason}</p>
      {item.evidence.length + item.missing.length > 0 && (
        <details>
          <summary>หลักฐาน</summary>
          <TextList title="พบใน Resume" items={item.evidence} />
          <TextList title="ไม่พบ" items={item.missing} />
        </details>
      )}
    </div>
  );
}

function TextList({ title, items }: { title: string; items: string[] }) {
  if (items.length === 0) return null;
  return (
    <div>
      <h3>{title}</h3>
      <ul>{items.map((item, index) => <li key={index}>{item}</li>)}</ul>
    </div>
  );
}
