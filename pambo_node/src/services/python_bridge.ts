import axios from "axios";

const PYTHON_API_URL = process.env.PYTHON_API_URL || "http://localhost:8000";

export async function forwardToPython(message: string): Promise<string> {
  const res = await axios.post<{ response: string }>(
    `${PYTHON_API_URL}/chat`,
    { message },
    { timeout: 10000 }
  );

  return res.data.response;
}
