export type LatestStamp<T extends readonly unknown[]> = T extends readonly [] ? null : T[number];
