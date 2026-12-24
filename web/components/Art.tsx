import type { MatchLevel } from "@/lib/types";

const INK = "#2e2a33";
const SUN = "#ffd66b";

const BACKGROUNDS: Record<MatchLevel, string> = {
  strong_match: SUN,
  partial_match: "#fff",
  weak_match: "#f1f0f4",
};
const POSITIONS = [[27, 27], [73, 27], [27, 73], [73, 73]];
const TILTS = [-14, 0, 12, -10];

type ShapeProps = { criterion: string; level: number; fill: string };

// แต่ละด้านมีรูปทรงของตัวเอง ระดับยิ่งสูงรูปยิ่งใหญ่
export function Shape({ criterion, level, fill }: ShapeProps) {
  if (level === 0) return <circle r="4" fill="none" stroke={INK} strokeWidth="2" />;

  const size = 14 + level * 8;
  const half = size / 2;
  if (criterion === "skills") {
    return <path fill={fill} d={`M${-half} ${half}A${size} ${size} 0 0 1 ${half} ${-half}V${half}Z`} />;
  }
  if (criterion === "knowledge") return <circle fill={fill} r={half} />;
  if (criterion === "experience") return <rect fill={fill} x={-half} y={-half} width={size} height={size} />;
  return <path fill={fill} d={`M0 ${-half}L${half} ${half}H${-half}Z`} />;
}

type ArtProps = { matchLevel: MatchLevel; criteria: { criterion: string; level: number }[] };

export function Art({ matchLevel, criteria }: ArtProps) {
  return (
    <svg viewBox="0 0 100 100" aria-hidden="true">
      <rect width="100" height="100" fill={BACKGROUNDS[matchLevel]} />
      {criteria.map(({ criterion, level }, index) => (
        <g key={criterion} transform={`translate(${POSITIONS[index]})`}>
          {matchLevel === "strong_match" && (
            <Shape criterion={criterion} level={level} fill={index === 1 || index === 2 ? "#fff" : INK} />
          )}
          {matchLevel === "partial_match" && (
            <>
              <g transform="translate(4 4)">
                <Shape criterion={criterion} level={level} fill={SUN} />
              </g>
              <g stroke={INK} strokeWidth="1.8" strokeLinejoin="round">
                <Shape criterion={criterion} level={level} fill="none" />
              </g>
            </>
          )}
          {matchLevel === "weak_match" && (
            <g transform={`rotate(${TILTS[index]})`}>
              <Shape criterion={criterion} level={level} fill="url(#dots)" />
            </g>
          )}
        </g>
      ))}
    </svg>
  );
}

// ลายจุดที่ภาพของกลุ่ม "ยังไม่ตรง" ใช้ร่วมกัน
export function DotPattern() {
  return (
    <svg width="0" height="0" style={{ position: "absolute" }} aria-hidden="true">
      <pattern id="dots" width="3.6" height="3.6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
        <circle cx="1.8" cy="1.8" r="1.25" fill={INK} />
      </pattern>
    </svg>
  );
}
