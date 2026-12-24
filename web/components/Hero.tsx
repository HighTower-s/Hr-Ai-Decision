import type { CSSProperties } from "react";

import { CRITERIA } from "@/lib/candidates";
import type { MatchLevel } from "@/lib/types";
import { Art } from "./Art";

type Poster = { levels: number[]; matchLevel: MatchLevel; rotate: number; y: number; bubble?: string };

// ภาพตกแต่ง ไม่ใช่ผลของผู้สมัครจริง
const POSTERS: Poster[] = [
  { levels: [1, 2, 1, 2], matchLevel: "weak_match", rotate: -12, y: 18 },
  { levels: [3, 3, 3, 2], matchLevel: "partial_match", rotate: -6, y: 2 },
  { levels: [4, 3, 4, 3], matchLevel: "strong_match", rotate: 0, y: -8, bubble: "90" },
  { levels: [2, 2, 4, 3], matchLevel: "partial_match", rotate: 6, y: 2 },
  { levels: [2, 1, 1, 2], matchLevel: "weak_match", rotate: 12, y: 18 },
];

export function Hero({ onPick }: { onPick: () => void }) {
  return (
    <section className="hero wrap">
      <h1 lang="en">The Right One</h1>
      <p>AI &amp; Data Solution Intern</p>
      <div className="fan" aria-hidden="true">
        {POSTERS.map(({ levels, matchLevel, rotate, y, bubble }) => (
          <div key={rotate} className="poster" style={{ "--r": `${rotate}deg`, "--y": `${y}px` } as CSSProperties}>
            <Art matchLevel={matchLevel} criteria={CRITERIA.map(({ key }, i) => ({ criterion: key, level: levels[i] }))} />
            {bubble && <span className="bubble">{bubble}</span>}
          </div>
        ))}
      </div>
      <div className="actions">
        <button type="button" className="btn solid" onClick={onPick}>เลือกไฟล์ PDF</button>
      </div>
      <p className="hint">หรือลากมาวาง เฉพาะไฟล์ PDF สูงสุด 10 ไฟล์</p>
    </section>
  );
}
