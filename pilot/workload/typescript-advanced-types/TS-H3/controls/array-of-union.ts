export type UserArgs<F extends (...args: any[]) => unknown> = Parameters<F> extends [unknown, ...infer Tail] ? Tail[number][] : never;
