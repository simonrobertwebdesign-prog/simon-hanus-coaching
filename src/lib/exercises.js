// The exercise library: how-to text in src/data/exercises.json, pictures in public/exercises/.
// Both are made by exercise-library/ (see EXERCISE-LIBRARY.md).
import LIBRARY from "../data/exercises.json";

const key = (s) => String(s || "").toLowerCase().replace(/[^a-z0-9]/g, "");
const INDEX = new Map();
for (const e of LIBRARY) for (const n of [e.name, ...e.aliases]) INDEX.set(key(n), e);

export { LIBRARY };
export const findExercise = (name) => INDEX.get(key(name)) || null;
export const pictureFor = (e, still = false) => `${import.meta.env.BASE_URL}exercises/${e.slug}${still ? "-still" : ""}.svg`;
