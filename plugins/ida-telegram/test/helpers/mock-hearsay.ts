export const HEARSAY_TEST_URL = "http://hearsay.test";

export const CLEAN_HEARSAY_RESPONSE = {
  clean: true,
  incomplete: false,
  format_valid: true,
  ref_id: "hearsay-00000001",
  exchange_id: "ex_test",
  argdown: "",
  module_findings: [],
};

export function isHearsayAdjudicateUrl(url: string | URL | Request): boolean {
  const href = typeof url === "string" ? url : url instanceof URL ? url.href : url.url;
  return href.endsWith("/adjudicate");
}

export function startMockHearsayServer(): { url: string; stop: () => void } {
  const server = Bun.serve({
    port: 0,
    hostname: "127.0.0.1",
    fetch() {
      return Response.json(CLEAN_HEARSAY_RESPONSE);
    },
  });
  return {
    url: `http://127.0.0.1:${server.port}`,
    stop: () => server.stop(true),
  };
}
