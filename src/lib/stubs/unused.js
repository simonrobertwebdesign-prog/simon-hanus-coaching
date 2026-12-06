// jsPDF can turn web pages and SVGs into PDFs using html2canvas, DOMPurify and canvg.
// Our plan PDFs don't use those parts, so they point here instead and aren't shipped.
export default function unused() {
  throw new Error("Not included in this site's PDF maker.");
}
