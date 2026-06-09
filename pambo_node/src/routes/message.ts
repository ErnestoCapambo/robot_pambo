import { Router, Request, Response } from "express";
import { forwardToPython } from "../services/python_bridge";

export const messageRouter = Router();

messageRouter.post("/message", async (req: Request, res: Response) => {
  const { message } = req.body as { message: string };

  if (!message || typeof message !== "string") {
    res.status(400).json({ error: "Campo 'message' é obrigatório." });
    return;
  }

  try {
    const response = await forwardToPython(message);
    res.json({ response });
  } catch (err) {
    console.error("[pambo_node] Erro ao conectar com Python:", err);
    res.status(502).json({ error: "Serviço Python indisponível." });
  }
});
