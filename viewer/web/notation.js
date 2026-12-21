// Display palette derived from the ArchiMate 3.2 reference cards, N221 pp. 2–13.
// Each triplet is the fill, outline and secondary text color.
export const palette = {
  business: ["#fff1ae", "#d4a533", "#855d09"],
  application: ["#bdf2f5", "#46acb8", "#176773"],
  technology: ["#c9f3d4", "#5cb67c", "#236c48"],
  physical: ["#c9f3d4", "#5cb67c", "#236c48"],
  strategy: ["#ffdeb2", "#d79a45", "#8d5117"],
  motivation: ["#dedaff", "#9484da", "#5948a2"],
  implementation_migration: ["#ffdcdc", "#d78282", "#984747"],
  composite: ["#f4e0f2", "#bc83b8", "#73426f"],
  connector: ["#ffffff", "#344054", "#344054"],
};

export const relationshipTypes = [
  "Composition",
  "Aggregation",
  "Assignment",
  "Realization",
  "Serving",
  "Access",
  "Influence",
  "Association",
  "Triggering",
  "Flow",
  "Specialization",
];

export function lineStyle(edge) {
  const { type, accessMode, directed } = edge;
  const read = ["read", "readWrite"].includes(accessMode);
  const write = ["write", "readWrite"].includes(accessMode);
  // marker at source, marker at target, dash pattern
  return {
    Composition: ["diamond"],
    Aggregation: ["hollow"],
    Assignment: ["dot", "arrow"],
    Realization: [null, "triangle", "6 5"],
    Serving: [null, "open"],
    Access: [read ? "open" : null, write ? "open" : null, "3 4"],
    Influence: [null, "open", "6 4"],
    Association: [null, directed ? "open" : null],
    Triggering: [null, "arrow"],
    Flow: [null, "arrow", "7 5"],
    Specialization: [null, "triangle"],
  }[type];
}

const diamond = "M0 7L7 3L14 7L7 11Z";
export const marks = {
  diamond: [diamond, 14],
  hollow: [diamond, 14, "white"],
  arrow: ["M2 3L11 7L2 11Z", 11],
  open: ["M2 2L11 7L2 12", 11, "none"],
  triangle: ["M1 1L12 7L1 13Z", 12, "white"],
  dot: ["M6 7a3 3 0 1 1 -6 0a3 3 0 1 1 6 0", 6],
};

// 24-unit paths for the upper-right notation symbol on each element.
const glyphs = {
  Process: "M2 9H13V5L22 12L13 19V15H2Z",
  Function: "M2 9L12 4L22 9V19L12 14L2 19Z",
  Service: "M8 6H16A6 6 0 0 1 16 18H8A6 6 0 0 1 8 6Z",
  Event: "M2 6H16A6 6 0 0 1 16 18H2L6 12Z",
  Interaction: "M10 3A9 9 0 0 0 10 21ZM14 3A9 9 0 0 1 14 21Z",
  Collaboration:
    "M15 12a7 7 0 1 1-14 0a7 7 0 1 1 14 0M23 12a7 7 0 1 1-14 0a7 7 0 1 1 14 0",
  Interface: "M1 12H7M22 12a7.5 7.5 0 1 1-15 0a7.5 7.5 0 1 1 15 0",
  Object: "M2 5H22V19H2ZM2 9H22",
  BusinessActor:
    "M15 5a3 3 0 1 1-6 0a3 3 0 1 1 6 0M12 8V15M5 11H19M6 22L12 15L18 22",
  BusinessRole: "M6 5H18C24 5 24 19 18 19H6C0 19 0 5 6 5M18 5C12 5 12 19 18 19",
  Product: "M2 4H22V20H2ZM2 9H13V4",
  Contract: "M2 4H22V20H2ZM2 9H22M2 15H22",
  Representation: "M2 5H22V17Q17 13 12 17T2 17ZM2 9H22",
  ApplicationComponent:
    "M6 2H21V22H6V18M6 6V2M6 10V14M2 6H10V10H2ZM2 14H10V18H2Z",
  Node: "M2 7L8 3H22V17L16 21H2ZM2 7H16L22 3M16 7V21",
  Device: "M3 3H21V16H3ZM3 20H21L18 16H6Z",
  SystemSoftware: "M17 14a8 8 0 1 1-16 0a8 8 0 1 1 16 0M5 7C11 -3 28 5 19 17",
  Path: "M9 6L2 12L9 18M15 6L22 12L15 18M2 12H22",
  CommunicationNetwork:
    "M5 5H20L16 19H2ZM3 3H7V7H3ZM18 3H22V7H18ZM14 17H18V21H14ZM1 17H5V21H1Z",
  Artifact: "M3 3H15L21 9V21H3ZM15 3V9H21",
  Facility: "M2 2H6V13L14 9V13L22 9V21H2Z",
  Equipment:
    "M14 15a5 5 0 1 1-10 0a5 5 0 1 1 10 0M9 7V10M9 20V23M1 15H4M14 15H17M3 9L5 11M13 19L15 21M3 21L5 19M13 11L15 9M21 5a3 3 0 1 1-6 0a3 3 0 1 1 6 0",
  DistributionNetwork: "M2 12L8 6V10H16V6L22 12L16 18V14H8V18Z",
  Material: "M2 12L7 3H17L22 12L17 21H7ZM7 17H17M6 12L9 7M15 7L18 12",
  Resource: "M2 6H20V18H2ZM20 10H23V14H20M7 10V14M12 10V14",
  Capability: "M2 16H16V2H22V22H2ZM9 22V9H22M16 16H22M16 16V22",
  ValueStream: "M2 5H14L22 12L14 19H2L9 12Z",
  CourseOfAction:
    "M3 21L12 9M5 9H12V16M22 7a5 5 0 1 1-10 0a5 5 0 1 1 10 0M17 6V8",
  Driver:
    "M20 12a8 8 0 1 1-16 0a8 8 0 1 1 16 0M1 12H23M12 1V23M4 4L20 20M4 20L20 4",
  Assessment: "M22 9a7 7 0 1 1-14 0a7 7 0 1 1 14 0M10 14L2 22",
  Goal: "M22 12a10 10 0 1 1-20 0a10 10 0 1 1 20 0M17 12a5 5 0 1 1-10 0a5 5 0 1 1 10 0",
  Outcome:
    "M18 14a8 8 0 1 1-16 0a8 8 0 1 1 16 0M10 14L22 2M11 9L10 14L15 13M18 6V2M18 6H22",
  Principle: "M4 4H20V20H4ZM12 7V13M12 16V17",
  Requirement: "M6 5H22L18 19H2Z",
  Constraint: "M6 5H22L18 19H2ZM9 5L5 19",
  Value: "M22 12a10 6 0 1 1-20 0a10 6 0 1 1 20 0",
  Meaning:
    "M6 16C0 15 1 8 5 8C4 3 10 3 12 6C17 2 24 6 21 10C25 16 18 18 15 16Q11 19 6 16M5 19H6M2 22H3",
  WorkPackage: "M15 10a7 7 0 1 1-14 0a7 7 0 1 1 14 0M8 17H22L18 13M22 17L18 21",
  Plateau: "M2 19H15M6 12H19M10 5H23",
  Gap: "M20 12a8 8 0 1 1-16 0a8 8 0 1 1 16 0M1 10H23M1 14H23",
  Grouping: "M2 7H22V20H2ZM2 7V3H10V7",
  Location:
    "M12 22Q4 14 4 9A8 8 0 0 1 20 9Q20 14 12 22ZM15 9a3 3 0 1 1-6 0a3 3 0 1 1 6 0",
};
glyphs.Stakeholder = glyphs.BusinessRole;
glyphs.Deliverable = glyphs.Representation;
export function glyph(type) {
  return (
    glyphs[type] ||
    glyphs[
      type.replace(/^(Application|Business|Technology|Implementation|Data)/, "")
    ]
  );
}
