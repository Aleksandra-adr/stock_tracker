export interface Product {
  id: string;
  title: string;
  description: string;
  category: string;
  price: number;
  currency: string;
  inStock: boolean;
  rating: number;
  imageUrl: string;
  tags: string[];
  createdAt: string;
}

export interface ProductQuery {
  category?: string;
  search?: string;
  minPrice?: number;
  maxPrice?: number;
  inStock?: boolean;
  tags?: string[];
  sortBy?: "price" | "rating" | "createdAt" | "title";
  sortOrder?: "asc" | "desc";
  page?: number;
  pageSize?: number;
}

export interface PagedResult<T> {
  items: T[];
  total: number;
  page: number;
  pageSize: number;
  totalPages: number;
}
