export type FailureCode<R> = R extends { ok: false } ? string : never;
