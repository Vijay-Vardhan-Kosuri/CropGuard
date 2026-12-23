import { describe, it, expect } from "vitest";
import { apiClient } from "../api/client";

describe("apiClient", () => {
  it("sets JSON content-type header by default", () => {
    expect(apiClient.defaults.headers["Content-Type"]).toBe("application/json");
  });
});
