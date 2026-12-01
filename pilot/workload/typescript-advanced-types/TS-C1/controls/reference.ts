export type EventMap<E extends { type: string; payload: unknown }> = { [Event in E as Event["type"]]: Event["payload"] };
