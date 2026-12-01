export type PublicFields<T> = Pick<T, Exclude<keyof T, `_${string}`>>;
