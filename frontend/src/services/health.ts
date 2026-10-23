import { getJson } from "./http/client";
import type { HealthStatus } from "../types/health";

export function getHealth(signal?: AbortSignal): Promise<HealthStatus> {
  return getJson<HealthStatus>("/health", signal);
}
