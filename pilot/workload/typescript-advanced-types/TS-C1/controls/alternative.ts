export type EventMap<E extends { type: string; payload: unknown }> = { [Name in E["type"]]: Extract<E, { type: Name }>["payload"] };
