import { seedProducts } from "../data/products";
import { PagedResult, Product, ProductQuery } from "../types";

class ProductRepository {
  private products: Product[] = [...seedProducts];

  findAll(query: ProductQuery): PagedResult<Product> {
    let result = [...this.products];

    if (query.category) {
      const category = query.category.toLowerCase();
      result = result.filter((p) => p.category.toLowerCase() === category);
    }

    if (query.search) {
      const search = query.search.toLowerCase();
      result = result.filter(
        (p) =>
          p.title.toLowerCase().includes(search) ||
          p.description.toLowerCase().includes(search)
      );
    }

    if (query.minPrice !== undefined) {
      result = result.filter((p) => p.price >= query.minPrice!);
    }

    if (query.maxPrice !== undefined) {
      result = result.filter((p) => p.price <= query.maxPrice!);
    }

    if (query.inStock !== undefined) {
      result = result.filter((p) => p.inStock === query.inStock);
    }

    if (query.tags && query.tags.length > 0) {
      result = result.filter((p) => query.tags!.every((tag) => p.tags.includes(tag)));
    }

    const sortBy = query.sortBy ?? "createdAt";
    const sortOrder = query.sortOrder ?? "desc";
    result.sort((a, b) => {
      const aVal = a[sortBy];
      const bVal = b[sortBy];
      const cmp = typeof aVal === "string" ? aVal.localeCompare(bVal as string) : (aVal as number) - (bVal as number);
      return sortOrder === "asc" ? cmp : -cmp;
    });

    const total = result.length;
    const page = query.page ?? 1;
    const pageSize = query.pageSize ?? 10;
    const totalPages = Math.max(1, Math.ceil(total / pageSize));
    const start = (page - 1) * pageSize;
    const items = result.slice(start, start + pageSize);

    return { items, total, page, pageSize, totalPages };
  }

  findById(id: string): Product | undefined {
    return this.products.find((p) => p.id === id);
  }

  listCategories(): string[] {
    return [...new Set(this.products.map((p) => p.category))].sort();
  }
}

export const productRepository = new ProductRepository();
