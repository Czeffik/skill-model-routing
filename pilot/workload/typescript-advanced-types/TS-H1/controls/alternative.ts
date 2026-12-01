export type FailureCode<R> = Extract<R, { ok: false }> extends { code: infer C } ? (C extends string ? C : never) : never;
