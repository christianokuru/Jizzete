CREATE TABLE "order_items" (
	"order_id" uuid NOT NULL,
	"product_slug" text NOT NULL,
	"name" text NOT NULL,
	"unit_price" integer NOT NULL,
	"quantity" smallint NOT NULL,
	CONSTRAINT "order_items_order_id_product_slug_pk" PRIMARY KEY("order_id","product_slug"),
	CONSTRAINT "order_items_price_positive" CHECK ("order_items"."unit_price" > 0),
	CONSTRAINT "order_items_quantity" CHECK ("order_items"."quantity" between 1 and 20)
);
--> statement-breakpoint
CREATE TABLE "orders" (
	"id" uuid PRIMARY KEY NOT NULL,
	"reference" text NOT NULL,
	"customer_name" text NOT NULL,
	"customer_phone" text NOT NULL,
	"customer_area" text NOT NULL,
	"customer_note" text,
	"total" integer NOT NULL,
	"status" text DEFAULT 'new' NOT NULL,
	"created_at" timestamp with time zone DEFAULT now() NOT NULL,
	CONSTRAINT "orders_reference_unique" UNIQUE("reference"),
	CONSTRAINT "orders_total_positive" CHECK ("orders"."total" > 0),
	CONSTRAINT "orders_status" CHECK ("orders"."status" in ('new', 'confirmed', 'paid', 'delivered', 'cancelled'))
);
--> statement-breakpoint
CREATE TABLE "products" (
	"slug" text PRIMARY KEY NOT NULL,
	"name" text NOT NULL,
	"meaning" text NOT NULL,
	"type" text NOT NULL,
	"summary" text NOT NULL,
	"description" text NOT NULL,
	"price" integer NOT NULL,
	"materials" text NOT NULL,
	"dimensions" text NOT NULL,
	"bulb" text NOT NULL,
	"wall" text NOT NULL,
	"available" boolean DEFAULT true NOT NULL,
	"pairs_with" text[] DEFAULT '{}' NOT NULL,
	"sort_order" smallint NOT NULL,
	CONSTRAINT "products_slug_format" CHECK ("products"."slug" ~ '^[a-z0-9-]{1,40}$'),
	CONSTRAINT "products_type" CHECK ("products"."type" in ('table', 'floor', 'pendant', 'wall')),
	CONSTRAINT "products_price_positive" CHECK ("products"."price" > 0),
	CONSTRAINT "products_wall_hex" CHECK ("products"."wall" ~ '^#[0-9a-f]{6}$')
);
--> statement-breakpoint
ALTER TABLE "order_items" ADD CONSTRAINT "order_items_order_id_orders_id_fk" FOREIGN KEY ("order_id") REFERENCES "public"."orders"("id") ON DELETE cascade ON UPDATE no action;--> statement-breakpoint
ALTER TABLE "order_items" ADD CONSTRAINT "order_items_product_slug_products_slug_fk" FOREIGN KEY ("product_slug") REFERENCES "public"."products"("slug") ON DELETE no action ON UPDATE cascade;