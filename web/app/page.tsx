"use client";

import { type DragEvent, useEffect, useRef, useState } from "react";

import { DotPattern } from "@/components/Art";
import { CandidateCard } from "@/components/CandidateCard";
import { CandidateDetail } from "@/components/CandidateDetail";
import { Hero } from "@/components/Hero";
import { Toolbar } from "@/components/Toolbar";
import { filterAndSort, type Filter, type Sort } from "@/lib/candidates";
import { downloadJson } from "@/lib/downloadJson";
import type { Candidate } from "@/lib/types";

const MAX_FILES = 10;

async function analyze(file: File): Promise<Partial<Candidate>> {
  const body = new FormData();
  body.append("file", file);
  try {
    const response = await fetch("/api/analyze", { method: "POST", body });
    const data = await response.json();
    if (response.ok) return { status: "done", result: data };
    return { status: "error", error: typeof data.detail === "string" ? data.detail : "The request failed" };
  } catch {
    return { status: "error", error: "Could not reach the server. Please try again" };
  }
}

export default function Home() {
  const [candidates, setCandidates] = useState<Candidate[]>([]);
  const [selectedId, setSelectedId] = useState<string>();
  const [panelWidth, setPanelWidth] = useState(520);
  const [filter, setFilter] = useState<Filter>("all");
  const [sort, setSort] = useState<Sort>({ key: "overall", descending: true });
  const [toast, setToast] = useState<{ text: string }>();
  const [isDragging, setIsDragging] = useState(false);
  const fileInput = useRef<HTMLInputElement>(null);
  const queue = useRef<Candidate[]>([]);
  const isRunning = useRef(false);

  const visible = filterAndSort(candidates, filter, sort);
  const done = candidates.filter(({ status }) => status === "done");
  const selected = candidates.find(({ id }) => id === selectedId);

  useEffect(() => {
    if (!toast) return;
    const timer = setTimeout(() => setToast(undefined), 8000);
    return () => clearTimeout(timer);
  }, [toast]);

  function update(id: string, change: Partial<Candidate>) {
    setCandidates((current) => current.map((item) => (item.id === id ? { ...item, ...change } : item)));
  }

  // ส่งทีละไฟล์ เพราะ Gemini แบบฟรีจำกัดจำนวนครั้งต่อนาที
  async function runQueue() {
    if (isRunning.current) return;
    isRunning.current = true;
    let next: Candidate | undefined;
    while ((next = queue.current.shift())) {
      update(next.id, { status: "analyzing" });
      update(next.id, await analyze(next.file));
    }
    isRunning.current = false;
  }

  function addFiles(files: File[]) {
    const isPdf = (file: File) => file.type === "application/pdf" || /\.pdf$/i.test(file.name);
    const pdfs = files.filter(isPdf);
    const others = files.filter((file) => !isPdf(file));
    const accepted = pdfs.slice(0, MAX_FILES - candidates.length);
    const skipped = pdfs.length - accepted.length;
    const notes = [];
    if (others.length > 0) notes.push(`รับเฉพาะไฟล์ PDF ไม่ได้เพิ่ม ${others.map(({ name }) => name).join(", ")}`);
    if (skipped > 0) notes.push(`ใส่ได้สูงสุด ${MAX_FILES} ไฟล์ ข้ามไป ${skipped} ไฟล์`);
    setToast(notes.length > 0 ? { text: notes.join(" · ") } : undefined);

    const added = accepted.map((file): Candidate => ({ id: crypto.randomUUID(), file, status: "queued" }));
    setCandidates((current) => [...current, ...added]);
    queue.current.push(...added);
    runQueue();
  }

  function retry(candidate: Candidate) {
    update(candidate.id, { status: "queued", error: undefined });
    queue.current.push(candidate);
    runQueue();
  }

  function remove(id: string) {
    queue.current = queue.current.filter((candidate) => candidate.id !== id);
    setCandidates((current) => current.filter((candidate) => candidate.id !== id));
    if (id === selectedId) setSelectedId(undefined);
  }

  function handleDragOver(event: DragEvent) {
    event.preventDefault();
    if (event.dataTransfer.types.includes("Files")) setIsDragging(true);
  }

  function handleDragLeave(event: DragEvent) {
    // เลื่อนเมาส์ข้ามกล่องข้างในก็เกิด dragleave จึงนับเฉพาะตอนออกจากหน้าเว็บจริง
    if (!event.currentTarget.contains(event.relatedTarget as Node)) setIsDragging(false);
  }

  function handleDrop(event: DragEvent) {
    event.preventDefault();
    setIsDragging(false);
    addFiles([...event.dataTransfer.files]);
  }

  function downloadAll() {
    downloadJson("resume-results.json", done.map(({ file, result }) => ({ filename: file.name, ...result })));
  }

  const pickFiles = () => fileInput.current?.click();

  return (
    <div className="page" onDragOver={handleDragOver} onDragLeave={handleDragLeave} onDrop={handleDrop}>
      <DotPattern />
      <header className="wrap">
        <div className="logo">
          {/* eslint-disable-next-line @next/next/no-img-element */}
          <img src="/icon.svg" alt="" width="26" height="26" />
          Resume Analyzer
        </div>
      </header>

      <main>
        {candidates.length === 0 ? (
          <Hero onPick={pickFiles} />
        ) : (
          <section className="board wrap">
            <div className="head">
              <div>
                <h1 className="board-title">AI &amp; Data Solution Intern</h1>
                <p className="meta" aria-live="polite">วิเคราะห์แล้ว {done.length} จาก {candidates.length} ไฟล์</p>
              </div>
              <div className="actions">
                {done.length > 0 && (
                  <button type="button" className="btn" onClick={downloadAll}>ดาวน์โหลดทั้งหมด</button>
                )}
                <button type="button" className="btn solid" onClick={pickFiles}>เพิ่มไฟล์</button>
              </div>
            </div>

            <Toolbar candidates={candidates} filter={filter} sort={sort} onFilter={setFilter} onSort={setSort} />

            <div className="grid">
              {visible.map((candidate, index) => (
                <CandidateCard
                  key={candidate.id}
                  candidate={candidate}
                  rank={index + 1}
                  sortKey={sort.key}
                  onOpen={() => setSelectedId(candidate.id)}
                  onRetry={() => retry(candidate)}
                  onRemove={() => remove(candidate.id)}
                />
              ))}
            </div>
            {visible.length === 0 && (
              <div className="none">
                <p>ไม่มีไฟล์ในกลุ่มนี้</p>
                <button type="button" className="btn" onClick={() => setFilter("all")}>ดูทั้งหมด</button>
              </div>
            )}
          </section>
        )}
      </main>

      <footer className="wrap">
        <p>ข้อความใน Resume ถูกส่งไป Google Gemini และหน้านี้ไม่เก็บไฟล์หรือผล</p>
        <p>คะแนนอาจต่างกันในแต่ละรอบ คนเป็นผู้ตัดสินใจขั้นสุดท้าย</p>
      </footer>

      {selected?.result && (
        <CandidateDetail
          file={selected.file}
          result={selected.result}
          width={panelWidth}
          onResize={setPanelWidth}
          onClose={() => setSelectedId(undefined)}
          onRemove={() => remove(selected.id)}
        />
      )}

      <div role="status">{toast && (
          <div className="toast">
            <span aria-hidden="true">⚠</span>
            <p>{toast.text}</p>
            <button type="button" aria-label="ปิดข้อความ" onClick={() => setToast(undefined)}>×</button>
          </div>
        )}</div>
      {isDragging && <div className="drop">วางไฟล์ได้เลย</div>}
      <input
        ref={fileInput}
        type="file"
        accept="application/pdf,.pdf"
        multiple
        hidden
        onChange={(event) => {
          addFiles([...(event.target.files ?? [])]);
          // ล้างค่า เพื่อให้เลือกไฟล์เดิมซ้ำได้
          event.target.value = "";
        }}
      />
    </div>
  );
}
