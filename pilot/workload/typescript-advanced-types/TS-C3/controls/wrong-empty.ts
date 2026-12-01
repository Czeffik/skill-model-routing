export type LatestStamp<T extends readonly unknown[]> = T extends readonly [...unknown[], infer Last] ? Last : undefined;
