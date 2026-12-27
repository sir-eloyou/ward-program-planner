// Trust only indexes into this fixed set. No imported SVG or arbitrary URLs.
const frames = [
  "Original leaves",
  "Classic single",
  "Classic double",
  "Corner diamonds",
  "Olive branch",
  "Ornamental",
  "Minimal",
];
const marks = [
  "Original symbol",
  "Open book",
  "Olive sprig",
  "Morning light",
  "Lily",
  "North star",
  "No symbol",
];
function choice(i, set) {
  return Number.isInteger(i) && i >= 0 && i < set.length ? i : 0;
}
function styleOf(program = {}) {
  const p = program.paperStyle || {};
  return { frame: choice(p.frame, frames), mark: choice(p.mark, marks) };
}
function svg(size, content) {
  return (
    '<svg xmlns="http://www.w3.org/2000/svg" width="' +
    size +
    '" height="' +
    size +
    '" viewBox="0 0 ' +
    size +
    " " +
    size +
    '" fill="none" stroke="#294e63" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' +
    content +
    "</svg>"
  );
}
const foil = "#b58a46";
const ring = (x, y, r) =>
  '<circle cx="' +
  x +
  '" cy="' +
  y +
  '" r="' +
  r +
  '" fill="' +
  foil +
  '" stroke="none"/>';
const beam = (x, y, deg, inner, outer) =>
  '<path transform="rotate(' +
  deg +
  " " +
  x +
  " " +
  y +
  ')" d="M' +
  x +
  " " +
  (y - inner) +
  "V" +
  (y - outer) +
  '" stroke="' +
  foil +
  '"/>';
const corners = [
  null,
  null,
  null,
  svg(
    82,
    '<path d="M4 54V4H54M11 41V11H41M14 24L24 14L34 24L24 34Z"/>' +
      ring(24, 24, 4),
  ),
  svg(
    82,
    '<path d="M7 70Q4 5 70 7" stroke="#9b773a"/><path fill="#476c5a" stroke="none" d="M8 59Q18 42 29 46Q25 57 8 59M14 37Q-1 26 4 13Q16 18 14 37M32 16Q15 14 19 3Q33 4 32 16M44 12Q52 12 50 30Q39 27 44 12M55 8Q68 9 70 20Q58 22 55 8"/>' +
      ring(27, 29, 4),
  ),
  svg(
    82,
    '<path d="M6 70V30C6 8 33 8 33 23S10 29 19 20M70 6H30C8 6 8 33 23 33S29 10 20 19" stroke="#956a2c"/>' +
      ring(40, 12, 3) +
      ring(12, 40, 3),
  ),
  null,
];
const petals = Array.from(
  { length: 6 },
  (_, i) =>
    '<path transform="rotate(' +
    i * 60 +
    ' 40 40)" d="M40 40Q21 25 40 8Q59 25 40 40Z"/>',
).join("");
const logos = [
  null,
  svg(
    80,
    '<path d="M40 24Q25 14 7 17V59Q25 56 40 65Q55 56 73 59V17Q55 14 40 24V65M15 27L32 31M15 36L32 40M48 31L65 27M48 40L65 36"/>' +
      ring(40, 14, 4),
  ),
  svg(
    80,
    '<path d="M12 68Q28 29 65 11"/><path fill="#486d5b" stroke="none" d="M20 53Q5 47 12 25Q26 37 20 53M29 41Q44 32 59 45Q43 51 29 41M37 30Q24 14 34 5Q43 11 37 30M48 23Q62 16 74 25Q61 36 48 23"/>' +
      ring(28, 56, 4),
  ),
  svg(
    80,
    '<path d="M6 52H74M17 61H63M27 69H53"/><path stroke="#b58a46" d="M19 52A21 21 0 0 1 61 52"/>' +
      Array.from({ length: 7 }, (_, i) =>
        beam(40, 52, i * 25 - 75, 26, 35),
      ).join(""),
  ),
  svg(80, petals + ring(40, 40, 6)),
  svg(
    80,
    '<path d="M40 4L46 34L76 40L46 46L40 76L34 46L4 40L34 34Z"/>' +
      ring(40, 40, 4) +
      [45, 135, 225, 315].map((i) => beam(40, 40, i, 15, 26)).join(""),
  ),
  null,
];
module.exports = { frames, marks, styleOf, corners, logos };
