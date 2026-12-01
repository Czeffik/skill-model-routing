export type EnabledValues<C extends { [K in keyof C]: { enabled: boolean; value: unknown } }> = { [K in { [P in keyof C]: C[P]["enabled"] extends true ? P : never }[keyof C]]: C[K]["value"] };
