import { Router } from "express";
import { z } from "zod";
import { productRepository } from "../repositories/productRepository";

export const productsRouter = Router();

const querySchema = z.object({
  category: z.string().optional(),
  search: z.string().optional(),
  minPrice: z.coerce.number().nonnegative().optional(),
  maxPrice: z.coerce.number().nonnegative().optional(),
  inStock: z
    .enum(["true", "false"])
    .transform((v) => v === "true")
    .optional(),
  tags: z
    .string()
    .transform((v) => v.split(",").map((t) => t.trim()).filter(Boolean))
    .optional(),
  sortBy: z.enum(["price", "rating", "createdAt", "title"]).optional(),
  sortOrder: z.enum(["asc", "desc"]).optional(),
  page: z.coerce.number().int().positive().optional(),
  pageSize: z.coerce.number().int().positive().max(100).optional()
});

productsRouter.get("/", (req, res) => {
  const parsed = querySchema.safeParse(req.query);
  if (!parsed.success) {
    return res.status(400).json({ error: "Некорректные параметры запроса", details: parsed.error.flatten() });
  }

  const result = productRepository.findAll(parsed.data);
  res.json(result);
});

productsRouter.get("/categories", (_req, res) => {
  res.json({ categories: productRepository.listCategories() });
});

productsRouter.get("/:id", (req, res) => {
  const product = productRepository.findById(req.params.id);
  if (!product) {
    return res.status(404).json({ error: "Товар не найден" });
  }
  res.json(product);
});
