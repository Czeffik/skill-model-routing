export type LatestStamp<T extends readonly unknown[]> =
  T extends readonly [infer Only] ? Only :
  T extends readonly [unknown, ...infer Tail] ? LatestStamp<Tail> : null;
