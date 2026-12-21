// aidlc-sensor-gatehouse-verify-scope.ts: AI-DLC sensor entry point for gatehouse-compliance.
//
// AI-DLC 2.12.0 only runs TypeScript sensor workers that export main(argv), so this
// wraps verify-scope.sh (kept as bash so it can also be run by hand) and passes its
// JSON line through. Anything that stops the script from producing a valid result
// is reported as pass: false, so the gate stays closed.
import { spawnSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

type SensorResult = { pass: boolean; findings: string[]; findings_count: number };

const script = join(dirname(fileURLToPath(import.meta.url)), "verify-scope.sh");

function fail(finding: string): SensorResult {
  return { pass: false, findings: [finding], findings_count: 1 };
}

function run(argv: string[]): SensorResult {
  const proc = spawnSync("bash", [script, ...argv], { encoding: "utf8", timeout: 55_000 });
  if (proc.error) return fail(`verify-scope.sh could not run: ${proc.error.message}`);
  if (proc.status !== 0) {
    const detail = (proc.stderr ?? "").trim().split("\n").pop() || `exit ${proc.status ?? proc.signal}`;
    return fail(`verify-scope.sh failed: ${detail}`);
  }
  const line = (proc.stdout ?? "").trim().split("\n").pop() ?? "";
  try {
    const result = JSON.parse(line);
    if (typeof result?.pass !== "boolean" || !Array.isArray(result.findings)) throw new Error();
    return { pass: result.pass, findings: result.findings, findings_count: result.findings.length };
  } catch {
    return fail(`verify-scope.sh returned invalid output: ${line || "(empty)"}`);
  }
}

export function main(argv: string[]): SensorResult {
  const result = run(argv);
  console.log(JSON.stringify(result));
  return result;
}

if (import.meta.main) main(process.argv.slice(2));
