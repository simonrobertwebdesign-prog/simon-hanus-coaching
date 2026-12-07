import { useState } from "react";
import { findExercise, pictureFor } from "../lib/exercises";
import { Modal } from "./ui";

function List({ title, items, ordered, level }) {
  if (!items?.length) return null;
  const Tag = ordered ? "ol" : "ul";
  const H = `h${level}`;
  return (
    <>
      <H className="howto-h">{title}</H>
      <Tag className="howto-list">{items.map((t) => <li key={t}>{t}</li>)}</Tag>
    </>
  );
}

const calm = () => typeof matchMedia === "function" && matchMedia("(prefers-reduced-motion: reduce)").matches;

// Picture and written steps for one exercise. level: heading level for the section titles.
export function HowTo({ ex, level = 3 }) {
  const [moving, setMoving] = useState(() => !calm());
  return (
    <div className="howto">
      <div className="howto-pic-wrap">
        <img className="howto-pic" src={pictureFor(ex, !moving)} alt={`${ex.name}: how it moves, with the working muscles shown in red and the helping muscles in amber`} width="400" height="300" loading="lazy" />
        <button type="button" className="howto-play" onClick={() => setMoving(!moving)}>{moving ? "Pause" : "Play"}</button>
      </div>
      <p className="small muted howto-meta"><b>Works:</b> {ex.muscles}. <b>You need:</b> {ex.kit}.</p>
      <List title="Set up" items={ex.setup} level={level} />
      <List title="Do it" items={ex.steps} ordered level={level} />
      <List title="Tips" items={ex.tips} level={level} />
      <List title="Avoid" items={ex.mistakes} level={level} />
      <p className="small muted">Sharp pain means stop. Tell your coach in Messages and they'll swap the exercise.</p>
    </div>
  );
}

// "How to" button that opens the picture and steps. Shows nothing if the exercise isn't in the library yet.
export function HowToButton({ name }) {
  const [open, setOpen] = useState(false);
  const ex = findExercise(name);
  if (!ex) return null;
  return (
    <>
      <button type="button" className="howto-btn" onClick={() => setOpen(true)} aria-label={`How to do ${name}`}>How to</button>
      {open && (
        <Modal onClose={() => setOpen(false)} label={`How to do ${ex.name}`}>
          <div className="howto-head">
            <h2 data-h="3" style={{ fontSize: "1.6rem" }}>{ex.name}</h2>
            <button type="button" className="x" aria-label="Close" onClick={() => setOpen(false)}>✕</button>
          </div>
          <HowTo ex={ex} />
        </Modal>
      )}
    </>
  );
}

// Fold-out version for inside the workout logger (already a pop-up, so no second pop-up on top).
export function HowToFold({ name }) {
  const ex = findExercise(name);
  if (!ex) return null;
  return (
    <details className="howto-fold">
      <summary>How to do it</summary>
      <HowTo ex={ex} level={4} />
    </details>
  );
}
