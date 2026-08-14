import request from "supertest";
import { describe, expect, it } from "vitest";
import { createApp } from "./app";

const app = createApp();

describe("GET /api/products", () => {
  it("возвращает список товаров с пагинацией по умолчанию", async () => {
    const res = await request(app).get("/api/products");
    expect(res.status).toBe(200);
    expect(res.body.items.length).toBeGreaterThan(0);
    expect(res.body.page).toBe(1);
  });

  it("фильтрует по категории", async () => {
    const res = await request(app).get("/api/products").query({ category: "Электроника" });
    expect(res.status).toBe(200);
    expect(res.body.items.every((p: any) => p.category === "Электроника")).toBe(true);
  });

  it("фильтрует по диапазону цены", async () => {
    const res = await request(app).get("/api/products").query({ minPrice: 5000, maxPrice: 10000 });
    expect(res.status).toBe(200);
    expect(res.body.items.every((p: any) => p.price >= 5000 && p.price <= 10000)).toBe(true);
  });

  it("ищет по тексту", async () => {
    const res = await request(app).get("/api/products").query({ search: "наушники" });
    expect(res.status).toBe(200);
    expect(res.body.items.length).toBeGreaterThan(0);
  });

  it("возвращает 400 при некорректных параметрах", async () => {
    const res = await request(app).get("/api/products").query({ sortBy: "unknown" });
    expect(res.status).toBe(400);
  });
});

describe("GET /api/products/:id", () => {
  it("возвращает товар по id", async () => {
    const res = await request(app).get("/api/products/p001");
    expect(res.status).toBe(200);
    expect(res.body.id).toBe("p001");
  });

  it("возвращает 404 для несуществующего id", async () => {
    const res = await request(app).get("/api/products/does-not-exist");
    expect(res.status).toBe(404);
  });
});

describe("GET /api/products/categories", () => {
  it("возвращает список уникальных категорий", async () => {
    const res = await request(app).get("/api/products/categories");
    expect(res.status).toBe(200);
    expect(Array.isArray(res.body.categories)).toBe(true);
    expect(new Set(res.body.categories).size).toBe(res.body.categories.length);
  });
});
