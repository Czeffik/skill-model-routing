export type UserArgs<F extends (...args: any[]) => unknown> = F extends (context: any, ...args: infer Args) => unknown ? Args : never;
