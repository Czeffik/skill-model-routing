export type FailureCode<R> = R extends { ok: false; code: infer Code extends string } ? Code : never;
