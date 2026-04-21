import { StreamResponse } from "./types";

const API_BASE_URL = "http://localhost:8000";

export async function fetchStateStream(): Promise<StreamResponse> {
    const response = await fetch(`${API_BASE_URL}/stream`, {
        cache: "no-store",
    });
    if (!response.ok) {
        throw new Error(`Failed to fetch stream: ${response.statusText}`);
    }
    return response.json();
}
