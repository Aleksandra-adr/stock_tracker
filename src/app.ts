import cors from "cors";
import express, { NextFunction, Request, Response } from "express";
import fs from "fs";
import path from "path";
import swaggerUi from "swagger-ui-express";
import YAML from "yaml";
import { productsRouter } from "./routes/products";

export function createApp() {
  const app = express();
  app.use(cors());
  app.use(express.json());

  app.get("/health", (_req, res) => {
    res.json({ status: "ok" });
  });

  const openapiPath = path.join(__dirname, "..", "openapi.yaml");
  if (fs.existsSync(openapiPath)) {
    const openapiDocument = YAML.parse(fs.readFileSync(openapiPath, "utf-8"));
    app.use("/docs", swaggerUi.serve, swaggerUi.setup(openapiDocument));
  }

  app.use("/api/products", productsRouter);

  app.use((_req: Request, res: Response) => {
    res.status(404).json({ error: "Маршрут не найден" });
  });

  app.use((err: Error, _req: Request, res: Response, _next: NextFunction) => {
    console.error(err);
    res.status(500).json({ error: "Внутренняя ошибка сервера" });
  });

  return app;
}
