/* Dropship HQ — dashboard data.
   Rewritten by /hq-refresh. Do not edit by hand.
   The dashboard reads this file via a <script> tag, which is why it's a JS
   assignment rather than JSON — a file:// page cannot fetch() local JSON. */
window.HQ = {
  syncedAt: null,
  sources:  { summary: "Never synced" },
  stores:   [],
  products: [],
  hunt:     [],
  suppliers:[],
  creative: [],
  social:   [],
  ads:      [],
  decisions:[],
  money:    null,
  series:   null,
  vault:    {}
};
