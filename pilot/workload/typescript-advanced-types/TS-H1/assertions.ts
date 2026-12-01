import type { Equal, Expect } from "./assert";
import type { FailureCode } from "./src/solution";

type Payment = { ok: true; value: 10 } | { ok: false; code: "busy" } | { ok: false; code: "gone" };
type Lookup = { ok: false; code: "missing" } | { ok: true; value: { code: "internal" } };

type PaymentCodes = Expect<Equal<FailureCode<Payment>, "busy" | "gone">>; // check: precise-codes
type SuccessOnly = Expect<Equal<FailureCode<{ ok: true; value: 0 } | { ok: true; value: 1 }>, never>>; // check: success-only
type LookupCodes = Expect<Equal<FailureCode<Lookup>, "missing">>; // check: unrelated-result
const valid: FailureCode<Payment> = "gone"; // check: valid-code
const invalid: FailureCode<Lookup> = "arbitrary"; // check: unknown-code rejects TS2322
