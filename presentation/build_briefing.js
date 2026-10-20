const path = require("path");
const pptxgen = require("pptxgenjs");

const pres = new pptxgen();
pres.defineLayout({ name: "BRIEF", width: 13.333, height: 7.5 });
pres.layout = "BRIEF";
pres.author = "Jatinder Singh";
pres.title = "32-GPU H100 reference — architecture and acceptance";
pres.subject = "Proposed design. Modeled costs. No measured benchmarks.";

const INK = "1B3A4B";
const CREAM = "F6F1E7";
const CARD = "FFFDF8";
const TEAL = "0E6B6B";
const GOLD = "8C6A3D";
const MUTED = "5C6B73";
const LINE = "D9D0C1";

function footer(slide, n, dark, x) {
  const color = dark ? "D9D0C1" : MUTED;
  const left = x || 0.5;
  slide.addText("Proposed design. Measured results in this repository: 0.", {
    x: left, y: 7.08, w: 9.5 - left, h: 0.24,
    fontFace: "Calibri", fontSize: 12, color, margin: 0,
  });
  slide.addText(n + "  /  8", {
    x: 10.3, y: 7.08, w: 2.5, h: 0.24,
    fontFace: "Calibri", fontSize: 12, color, align: "right", margin: 0,
  });
}

function title(slide, text) {
  slide.addText(text, {
    x: 0.5, y: 0.38, w: 12.3, h: 0.7,
    fontFace: "Georgia", fontSize: 32, color: INK, margin: 0,
  });
}

// 1. Title
{
  const s = pres.addSlide();
  s.background = { color: INK };
  s.addShape(pres.shapes.RECTANGLE, {
    x: 0, y: 0, w: 0.18, h: 7.5, fill: { color: TEAL },
  });
  s.addText("CUSTOMER BRIEFING", {
    x: 0.7, y: 1.35, w: 11, h: 0.32,
    fontFace: "Calibri", fontSize: 14, color: "E4C98A", margin: 0,
    charSpacing: 1.4,
  });
  s.addText("32-GPU H100 reference\narchitecture", {
    x: 0.7, y: 1.8, w: 11.5, h: 1.9,
    fontFace: "Georgia", fontSize: 44, color: CREAM, margin: 0,
  });
  s.addText("Four 8-GPU nodes, NVLink inside each node, NDR InfiniBand between nodes, and a production acceptance plan. This briefing describes a proposal.", {
    x: 0.7, y: 3.9, w: 10.2, h: 0.8,
    fontFace: "Calibri", fontSize: 18, color: "E7EEF1", margin: 0,
  });
  const facts = [
    ["4", "DGX-class nodes"],
    ["32", "H100 SXM GPUs"],
    ["NO-GO", "until measured"],
  ];
  facts.forEach((pair, i) => {
    const x = 0.7 + i * 4.05;
    s.addText(pair[0], {
      x, y: 5.15, w: 3.2, h: 0.5,
      fontFace: "Georgia", fontSize: 28, color: CREAM, margin: 0,
    });
    s.addText(pair[1], {
      x, y: 5.68, w: 3.2, h: 0.3,
      fontFace: "Calibri", fontSize: 14, color: "E4C98A", margin: 0,
    });
  });
  footer(s, "1", true);
}

// 2. Private inference
{
  const s = pres.addSlide();
  s.background = { color: CREAM };
  title(s, "Private clinical inference");
  s.addText("Weights and requests stay on the pod. A cheaper neocloud cash result does not move protected data.", {
    x: 0.5, y: 1.2, w: 7.4, h: 0.9,
    fontFace: "Calibri", fontSize: 18, color: INK, margin: 0,
  });
  const rows = [
    ["Clinical zone", "Identified records stay in the site's systems. Training jobs see released or synthetic data."],
    ["Inference zone", "Default-deny network policy. No public model API and no cloud token in the example manifest."],
    ["Evidence", "The imaging fixture is a geometric phantom, study id SYN-0001. It holds zero patient records."],
  ];
  rows.forEach((row, i) => {
    const y = 2.3 + i * 1.4;
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.5, y, w: 7.5, h: 1.22,
      fill: { color: CARD }, line: { color: LINE, width: 1 },
    });
    s.addText(row[0], {
      x: 0.72, y: y + 0.16, w: 7.1, h: 0.34,
      fontFace: "Georgia", fontSize: 18, color: INK, margin: 0,
    });
    s.addText(row[1], {
      x: 0.72, y: y + 0.54, w: 7.1, h: 0.52,
      fontFace: "Calibri", fontSize: 15, color: MUTED, margin: 0,
    });
  });
  s.addShape(pres.shapes.RECTANGLE, {
    x: 8.3, y: 1.2, w: 4.5, h: 5.4,
    fill: { color: INK },
  });
  s.addText("Decision", {
    x: 8.55, y: 1.5, w: 4.0, h: 0.3,
    fontFace: "Calibri", fontSize: 14, color: "E4C98A", margin: 0,
  });
  s.addText("Data residency can veto the lower price.", {
    x: 8.55, y: 2.05, w: 4.0, h: 1.5,
    fontFace: "Georgia", fontSize: 26, color: CREAM, margin: 0,
  });
  s.addText("The cost page keeps the cash visible and marks the neocloud ineligible when this switch is on. HIPAA attestation is not claimed.", {
    x: 8.55, y: 3.8, w: 4.0, h: 1.6,
    fontFace: "Calibri", fontSize: 15, color: "E7EEF1", margin: 0,
  });
  footer(s, "2", false);
}

// 3. Architecture
{
  const s = pres.addSlide();
  s.background = { color: CREAM };
  title(s, "What the four nodes contain");
  const stats = [
    ["32", "H100 SXM 80 GB"],
    ["2,560 GB", "HBM3 in the pod"],
    ["51.49 kW", "Planning load"],
    ["614 TB", "Usable filesystem"],
  ];
  stats.forEach((pair, i) => {
    const x = 0.5 + i * 3.15;
    s.addShape(pres.shapes.RECTANGLE, {
      x, y: 1.3, w: 3.0, h: 1.85,
      fill: { color: i === 2 ? INK : CARD },
      line: { color: i === 2 ? INK : LINE, width: 1 },
    });
    s.addText(pair[0], {
      x: x + 0.16, y: 1.48, w: 2.68, h: 0.7,
      fontFace: "Georgia", fontSize: 26, color: i === 2 ? CREAM : INK, margin: 0,
    });
    s.addText(pair[1], {
      x: x + 0.16, y: 2.25, w: 2.68, h: 0.55,
      fontFace: "Calibri", fontSize: 15, color: i === 2 ? "E4C98A" : MUTED, margin: 0,
    });
  });
  const nets = [
    ["Inside the node", "NVLink, 900 GB/s per GPU, four NVSwitch chips. One domain per server."],
    ["Between nodes", "Eight NDR 400 Gb/s ports per node, split across two QM9700 switches. No spine."],
    ["To storage", "Two 100GbE ports per node. Checkpoints do not share a congestion domain with NCCL."],
  ];
  nets.forEach((row, i) => {
    const x = 0.5 + i * 4.2;
    s.addText(row[0], {
      x, y: 3.5, w: 3.95, h: 0.4,
      fontFace: "Georgia", fontSize: 18, color: TEAL, margin: 0,
    });
    s.addText(row[1], {
      x, y: 4.0, w: 3.95, h: 1.3,
      fontFace: "Calibri", fontSize: 16, color: INK, margin: 0,
    });
  });
  s.addText("Slurm schedules exclusive training. Kubernetes schedules private inference. A node is in one pool at a time.", {
    x: 0.5, y: 5.55, w: 12.3, h: 0.7,
    fontFace: "Calibri", fontSize: 16, color: MUTED, margin: 0,
  });
  footer(s, "3", false);
}

// 4. Alternatives
{
  const s = pres.addSlide();
  s.background = { color: CREAM };
  title(s, "Shape that was kept");
  s.addShape(pres.shapes.RECTANGLE, {
    x: 0.5, y: 1.3, w: 6.0, h: 5.4,
    fill: { color: CARD }, line: { color: LINE, width: 1 },
  });
  s.addText("Selected", {
    x: 0.74, y: 1.5, w: 5.5, h: 0.34,
    fontFace: "Calibri", fontSize: 14, color: TEAL, margin: 0,
  });
  const kept = [
    "Four 8-GPU H100 SXM nodes, 640 GB HBM3 each.",
    "Two QM9700 switches, four NDR links from each node to each switch.",
    "Profile A racks: two systems, 20.4 kW, three power paths.",
    "Storage gates from the workloads: 48.0 GB/s read, 37.8 GB/s write.",
  ];
  kept.forEach((line, i) => {
    s.addText(line, {
      x: 0.74, y: 2.1 + i * 1.05, w: 5.5, h: 0.9,
      fontFace: "Calibri", fontSize: 16, color: INK, margin: 0,
    });
  });
  s.addShape(pres.shapes.RECTANGLE, {
    x: 6.8, y: 1.3, w: 6.0, h: 5.4,
    fill: { color: INK },
  });
  s.addText("Set aside for this first unit", {
    x: 7.04, y: 1.5, w: 5.5, h: 0.34,
    fontFace: "Calibri", fontSize: 14, color: "E4C98A", margin: 0,
  });
  const aside = [
    "One or two nodes: 405B BF16 weights are 810 GB.",
    "NVLink Switch System: different power and failure domain.",
    "Eight-rail leaf or a day-one spine: empty at four nodes.",
    "SuperPOD 40 GB/s per node: a larger fabric's design goal.",
  ];
  aside.forEach((line, i) => {
    s.addText(line, {
      x: 7.04, y: 2.1 + i * 1.05, w: 5.5, h: 0.9,
      fontFace: "Calibri", fontSize: 16, color: CREAM, margin: 0,
    });
  });
  footer(s, "4", false);
}

// 5. Evidence classes
{
  const s = pres.addSlide();
  s.background = { color: CREAM };
  title(s, "Three kinds of number");
  const cols = [
    [TEAL, "SPEC", "NVIDIA publications", "10.2 kW system maximum, 900 GB/s NVLink, 80 GB HBM3, BasePOD cable counts."],
    [GOLD, "MODELED", "This design's arithmetic", "$1.85M placeholder capital cost. $3.50 and $2.40 per GPU-hour. 51.49 kW pod load."],
    [INK, "MEASURED", "Runs on a named serial", "Register rows published with this repository: zero. Example fixtures are not runs."],
  ];
  cols.forEach((col, i) => {
    const x = 0.5 + i * 4.2;
    s.addShape(pres.shapes.RECTANGLE, {
      x, y: 1.35, w: 3.95, h: 3.55,
      fill: { color: CARD }, line: { color: LINE, width: 1 },
    });
    s.addShape(pres.shapes.RECTANGLE, {
      x, y: 1.35, w: 0.1, h: 3.55, fill: { color: col[0] },
    });
    s.addText(col[1], {
      x: x + 0.32, y: 1.55, w: 3.4, h: 0.42,
      fontFace: "Georgia", fontSize: 22, color: INK, margin: 0,
    });
    s.addText(col[2], {
      x: x + 0.32, y: 2.05, w: 3.4, h: 0.36,
      fontFace: "Calibri", fontSize: 15, color: TEAL, margin: 0,
    });
    s.addText(col[3], {
      x: x + 0.32, y: 2.55, w: 3.4, h: 2.05,
      fontFace: "Calibri", fontSize: 16, color: INK, margin: 0,
    });
  });
  s.addText("A DGX specification copied onto a Supermicro bill is still a DGX specification. The substitute chassis brings its own acceptance run.", {
    x: 0.5, y: 5.25, w: 12.3, h: 0.7,
    fontFace: "Calibri", fontSize: 16, color: MUTED, margin: 0,
  });
  footer(s, "5", false);
}

// 6. Money
{
  const s = pres.addSlide();
  s.background = { color: CREAM };
  title(s, "Three-year cash, modeled");
  s.addText("Anchors dated 2026-10-19. Not a quote. Utilization 70%. PUE 1.30. Electricity $0.12/kWh.", {
    x: 0.5, y: 1.15, w: 12.3, h: 0.4,
    fontFace: "Calibri", fontSize: 15, color: MUTED, margin: 0,
  });
  const money = [
    ["$2.89M", "On-premises pod", "Exact modeled cash $2,891,764.77. Capital, power, support, and staff."],
    ["$2.07M", "Neocloud at $3.50", "Exact modeled cash $2,069,152.00, including the egress assumption."],
    ["$4.90", "Crossover / GPU-hour", "Above this rate the pod's cash is lower. PHI can override either side."],
  ];
  money.forEach((item, i) => {
    const y = 1.75 + i * 1.6;
    s.addShape(pres.shapes.RECTANGLE, {
      x: 0.5, y, w: 12.3, h: 1.45,
      fill: { color: i === 2 ? INK : CARD },
      line: { color: i === 2 ? INK : LINE, width: 1 },
    });
    s.addText(item[0], {
      x: 0.74, y: y + 0.32, w: 4.3, h: 0.75,
      fontFace: "Georgia", fontSize: 32, color: i === 2 ? CREAM : INK, margin: 0,
    });
    s.addText(item[1], {
      x: 5.2, y: y + 0.22, w: 7.2, h: 0.4,
      fontFace: "Georgia", fontSize: 20, color: i === 2 ? "E4C98A" : TEAL, margin: 0,
    });
    s.addText(item[2], {
      x: 5.2, y: y + 0.7, w: 7.2, h: 0.5,
      fontFace: "Calibri", fontSize: 16, color: i === 2 ? "E7EEF1" : INK, margin: 0,
    });
  });
  footer(s, "6", false);
}

// 7. NO-GO
{
  const s = pres.addSlide();
  s.background = { color: CREAM };
  s.addShape(pres.shapes.RECTANGLE, {
    x: 0, y: 0, w: 4.3, h: 7.5, fill: { color: INK },
  });
  s.addText("CURRENT\nDECISION", {
    x: 0.4, y: 1.5, w: 3.5, h: 0.7,
    fontFace: "Calibri", fontSize: 14, color: "E4C98A", margin: 0,
  });
  s.addText("NO-GO", {
    x: 0.4, y: 2.3, w: 3.5, h: 0.9,
    fontFace: "Georgia", fontSize: 48, color: CREAM, margin: 0,
  });
  s.addText("The acceptance template ships with empty evidence. Filling it without logs is a failed handoff.", {
    x: 0.4, y: 3.5, w: 3.5, h: 1.6,
    fontFace: "Calibri", fontSize: 16, color: "E7EEF1", margin: 0,
  });
  const tests = [
    ["GPU health", "DCGM on one node at a time"],
    ["32-GPU all-reduce", "NCCL Tests, not the DCGM plugin"],
    ["Storage", "IOR at 48.0 and 37.8 GB/s"],
    ["Faults", "Drain, rank loss, link, drive"],
    ["Handoff", "Named operator and rollback"],
  ];
  tests.forEach((row, i) => {
    const y = 0.45 + i * 1.2;
    s.addText("NOT YET EXECUTED", {
      x: 4.7, y, w: 8, h: 0.28,
      fontFace: "Calibri", fontSize: 12, color: GOLD, margin: 0,
    });
    s.addText(row[0], {
      x: 4.7, y: y + 0.28, w: 8, h: 0.36,
      fontFace: "Georgia", fontSize: 20, color: INK, margin: 0,
    });
    s.addText(row[1], {
      x: 4.7, y: y + 0.66, w: 8, h: 0.3,
      fontFace: "Calibri", fontSize: 14, color: MUTED, margin: 0,
    });
  });
  footer(s, "7", false, 4.7);
}

// 8. Path to GO
{
  const s = pres.addSlide();
  s.background = { color: CREAM };
  title(s, "What changes the decision to GO");
  const steps = [
    ["1", "Run the matrix on the chassis that will be operated, and file serials with the logs."],
    ["2", "Pass 350 GB/s intra-node and 35 GB/s inter-node NCCL bus bandwidth."],
    ["3", "Pass IOR at 48.0 GB/s read and 37.8 GB/s write. Leave the SuperPOD 40 GB/s target on its own design."],
    ["4", "Name the operator, the open defects, and the manifest a rollback returns to."],
    ["5", "Record whether clinical data must stay on premises. Price does not answer that."],
  ];
  steps.forEach((step, i) => {
    const y = 1.3 + i * 1.05;
    s.addShape(pres.shapes.OVAL, {
      x: 0.5, y: y, w: 0.52, h: 0.52, fill: { color: i === 4 ? INK : TEAL },
    });
    s.addText(step[0], {
      x: 0.5, y: y + 0.08, w: 0.52, h: 0.38,
      fontFace: "Georgia", fontSize: 16, color: CREAM, align: "center", margin: 0,
    });
    s.addText(step[1], {
      x: 1.25, y: y + 0.06, w: 11.4, h: 0.6,
      fontFace: "Calibri", fontSize: 18, color: INK, margin: 0,
    });
  });
  footer(s, "8", false);
}

pres.writeFile({ fileName: path.join(__dirname, "executive-briefing.pptx") })
  .then(() => console.log("wrote executive-briefing.pptx"))
  .catch((err) => {
    console.error(err);
    process.exit(1);
  });
