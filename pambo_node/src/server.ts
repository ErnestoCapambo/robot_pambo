import express from "express";
import cors from "cors";
import dotenv from "dotenv";
import { messageRouter } from "./routes/message";

dotenv.config();

const app = express();
const PORT = process.env.PORT || 3001;

app.use(cors());
app.use(express.json());

app.use("/", messageRouter);

app.listen(PORT, () => {
  console.log(`[pambo_node] Servidor rodando na porta ${PORT}`);
});
