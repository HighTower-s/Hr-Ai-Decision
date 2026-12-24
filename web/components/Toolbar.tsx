import { useEffect, useRef, useState } from "react";

import { CRITERIA, MATCH_LABELS, type Filter, type Sort } from "@/lib/candidates";
import type { Candidate } from "@/lib/types";

const FILTERS = Object.entries({ all: "ทั้งหมด", ...MATCH_LABELS }) as [Filter, string][];
const SORT_OPTIONS = [{ key: "overall", label: "คะแนนรวม" }, ...CRITERIA];

type Props = {
  candidates: Candidate[];
  filter: Filter;
  sort: Sort;
  onFilter: (filter: Filter) => void;
  onSort: (sort: Sort) => void;
};

export function Toolbar({ candidates, filter, sort, onFilter, onSort }: Props) {
  const count = (value: Filter) =>
    value === "all" ? candidates.length : candidates.filter(({ result }) => result?.match_level === value).length;

  return (
    <div className="tools">
      <div className="chips" role="group" aria-label="กรองผล">
        {FILTERS.map(([value, label]) => (
          <button key={value} type="button" className="chip" aria-pressed={filter === value} onClick={() => onFilter(value)}>
            {label} {count(value)}
          </button>
        ))}
      </div>
      <div className="sort">
        <SortMenu selected={sort.key} onSelect={(key) => onSort({ ...sort, key })} />
        <button type="button" className="pill" onClick={() => onSort({ ...sort, descending: !sort.descending })}>
          {sort.descending ? "↓ มากไปน้อย" : "↑ น้อยไปมาก"}
        </button>
      </div>
    </div>
  );
}

function SortMenu({ selected, onSelect }: { selected: string; onSelect: (key: string) => void }) {
  const [isOpen, setIsOpen] = useState(false);
  const menu = useRef<HTMLDivElement>(null);
  const button = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (!isOpen) return;
    function closeOnOutsideClick(event: MouseEvent) {
      if (!menu.current?.contains(event.target as Node)) setIsOpen(false);
    }
    document.addEventListener("click", closeOnOutsideClick);
    return () => document.removeEventListener("click", closeOnOutsideClick);
  }, [isOpen]);

  function close() {
    setIsOpen(false);
    button.current?.focus();
  }

  return (
    <div ref={menu} className="menu" onKeyDown={(event) => event.key === "Escape" && isOpen && close()}>
      <button ref={button} type="button" className="pill" aria-expanded={isOpen} onClick={() => setIsOpen(!isOpen)}>
        <span className="sr-only">เรียงตาม </span>
        {SORT_OPTIONS.find(({ key }) => key === selected)?.label} <span aria-hidden="true">▾</span>
      </button>
      {isOpen && (
        <div className="pop" role="group" aria-label="เรียงตาม">
          {SORT_OPTIONS.map(({ key, label }) => (
            <button
              key={key}
              type="button"
              aria-pressed={selected === key}
              onClick={() => {
                onSelect(key);
                close();
              }}
            >
              <span>{label}</span>
              {selected === key && <span aria-hidden="true">✓</span>}
            </button>
          ))}
        </div>
      )}
    </div>
  );
}
