import { criterionLabel, MATCH_LABELS } from "@/lib/candidates";
import { openPdf } from "@/lib/openPdf";
import type { Candidate } from "@/lib/types";
import { Art } from "./Art";

type Props = {
  candidate: Candidate;
  rank: number;
  sortKey: string;
  onOpen: () => void;
  onRetry: () => void;
  onRemove: () => void;
};

export function CandidateCard({ candidate, rank, sortKey, onOpen, onRetry, onRemove }: Props) {
  const { file, status, result, error } = candidate;
  const sortedCriterion = result?.breakdown.find((item) => item.criterion === sortKey);

  return (
    <article className={`card ${status}`}>
      <div className="art">
        {result ? (
          <>
            <Art matchLevel={result.match_level} criteria={result.breakdown} />
            <span className="rank"><span className="sr-only">ลำดับ </span>{rank}</span>
          </>
        ) : (
          <div className="state">
            {status === "queued" && <span>รอคิว</span>}
            {status === "analyzing" && (
              <>
                <span className="busy" aria-hidden="true"><i /><i /><i /></span>
                <span>กำลังวิเคราะห์</span>
              </>
            )}
            {status === "error" && (
              <>
                <span>✕ ผิดพลาด</span>
                <span className="err" lang="en">{error}</span>
                <span className="actions">
                  <button type="button" className="btn solid" onClick={onRetry}>ลองใหม่</button>
                  <button type="button" className="btn" onClick={() => openPdf(file)}>เปิด PDF</button>
                </span>
              </>
            )}
          </div>
        )}
      </div>

      <button type="button" className="del" aria-label={`ลบ ${file.name}`} onClick={onRemove}>×</button>

      {result ? (
        <div className="info">
          <button type="button" className="name" onClick={onOpen}>{file.name}</button>
          <span className="score">{result.overall_score}</span>
          <span className="meta">
            <b>{MATCH_LABELS[result.match_level]}</b>
            {sortedCriterion && <><br />{criterionLabel(sortKey)} {sortedCriterion.score}</>}
            {result.warnings.length > 0 && <><br />⚠ มีคำเตือน</>}
          </span>
        </div>
      ) : (
        <p className="name">{file.name}</p>
      )}
    </article>
  );
}
