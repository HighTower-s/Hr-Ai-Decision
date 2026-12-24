import type { Candidate, MatchLevel } from "./types";

export const CRITERIA = [
  { key: "skills", label: "ทักษะ" },
  { key: "knowledge", label: "ความรู้" },
  { key: "experience", label: "ประสบการณ์" },
  { key: "tools", label: "เครื่องมือ" },
];

export const MATCH_LABELS: Record<MatchLevel, string> = {
  strong_match: "● ตรงมาก",
  partial_match: "◐ ตรงบางส่วน",
  weak_match: "○ ยังไม่ตรง",
};

export function criterionLabel(key: string): string {
  return CRITERIA.find((item) => item.key === key)?.label ?? key;
}

export type Filter = "all" | MatchLevel;
export type Sort = { key: string; descending: boolean };

function sortValue({ result }: Candidate, key: string): number | undefined {
  if (key === "overall") return result?.overall_score;
  return result?.breakdown.find((item) => item.criterion === key)?.level;
}

export function filterAndSort(candidates: Candidate[], filter: Filter, sort: Sort): Candidate[] {
  return candidates
    .filter((candidate) => filter === "all" || candidate.result?.match_level === filter)
    .sort((a, b) => {
      const first = sortValue(a, sort.key);
      const second = sortValue(b, sort.key);
      // ไฟล์ที่ยังไม่มีผลอยู่ท้ายเสมอ
      if (first === undefined || second === undefined) {
        return Number(first === undefined) - Number(second === undefined);
      }
      return sort.descending ? second - first : first - second;
    });
}
