BEGIN TRANSACTION;
CREATE TABLE IF NOT EXISTS "categories" (
	"id"	INTEGER,
	"name"	TEXT NOT NULL UNIQUE,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "manufacturers" (
	"id"	INTEGER,
	"name"	TEXT NOT NULL UNIQUE,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "order_items" (
	"id"	INTEGER,
	"order_id"	INTEGER NOT NULL,
	"product_id"	INTEGER NOT NULL,
	"quantity"	INTEGER NOT NULL CHECK("quantity" > 0),
	PRIMARY KEY("id" AUTOINCREMENT),
	FOREIGN KEY("order_id") REFERENCES "orders"("id") ON DELETE CASCADE,
	FOREIGN KEY("product_id") REFERENCES "products"("id")
);
CREATE TABLE IF NOT EXISTS "orders" (
	"id"	INTEGER,
	"order_article"	TEXT NOT NULL UNIQUE,
	"order_date"	TEXT NOT NULL,
	"delivery_date"	TEXT,
	"pickup_point_id"	INTEGER NOT NULL,
	"user_id"	INTEGER NOT NULL,
	"pickup_code"	TEXT NOT NULL,
	"status"	TEXT NOT NULL CHECK("status" IN ('Новый', 'Завершен')),
	PRIMARY KEY("id" AUTOINCREMENT),
	FOREIGN KEY("pickup_point_id") REFERENCES "pickup_points"("id"),
	FOREIGN KEY("user_id") REFERENCES "users"("id")
);
CREATE TABLE IF NOT EXISTS "pickup_points" (
	"id"	INTEGER,
	"address"	TEXT NOT NULL UNIQUE,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "products" (
	"id"	INTEGER,
	"article"	TEXT NOT NULL UNIQUE,
	"name"	TEXT NOT NULL,
	"unit"	TEXT NOT NULL,
	"price"	REAL NOT NULL CHECK("price" >= 0),
	"supplier_id"	INTEGER,
	"manufacturer_id"	INTEGER,
	"category_id"	INTEGER,
	"discount"	REAL NOT NULL DEFAULT 0 CHECK("discount" >= 0 AND "discount" <= 100),
	"stock"	INTEGER NOT NULL CHECK("stock" >= 0),
	"description"	TEXT,
	"photo_path"	TEXT,
	PRIMARY KEY("id" AUTOINCREMENT),
	FOREIGN KEY("category_id") REFERENCES "categories"("id"),
	FOREIGN KEY("manufacturer_id") REFERENCES "manufacturers"("id"),
	FOREIGN KEY("supplier_id") REFERENCES "suppliers"("id")
);
CREATE TABLE IF NOT EXISTS "suppliers" (
	"id"	INTEGER,
	"name"	TEXT NOT NULL UNIQUE,
	PRIMARY KEY("id" AUTOINCREMENT)
);
CREATE TABLE IF NOT EXISTS "users" (
	"id"	INTEGER,
	"role"	TEXT NOT NULL,
	"full_name"	TEXT NOT NULL,
	"login"	TEXT NOT NULL UNIQUE,
	"password"	TEXT NOT NULL,
	PRIMARY KEY("id" AUTOINCREMENT)
);
INSERT INTO "categories" VALUES (1,'Прихожая');
INSERT INTO "categories" VALUES (2,'Диван');
INSERT INTO "categories" VALUES (3,'Обувница');
INSERT INTO "categories" VALUES (4,'Пуф');
INSERT INTO "categories" VALUES (5,'Полка');
INSERT INTO "categories" VALUES (6,'Стул');
INSERT INTO "manufacturers" VALUES (1,'SVМЕБЕЛЬ');
INSERT INTO "manufacturers" VALUES (2,'Мебелони');
INSERT INTO "manufacturers" VALUES (3,'Инвуд');
INSERT INTO "manufacturers" VALUES (4,'RIDBERG');
INSERT INTO "manufacturers" VALUES (5,'Kaka');
INSERT INTO "orders" VALUES (1,'А112Т4, 2, G843H5, 2','2024-02-27 00:00:00','2024-04-20 00:00:00',1,7,'901','Новый');
INSERT INTO "orders" VALUES (2,'G843H5, 1, А112Т4, 1','2024-09-28 00:00:00','2024-04-21 00:00:00',11,8,'902','Новый');
INSERT INTO "orders" VALUES (3,'D325D4, 10, S432T5, 10','2024-03-21 00:00:00','2024-04-22 00:00:00',2,9,'903','Новый');
INSERT INTO "orders" VALUES (4,'F325D4, 5, D325D4, 4','2024-02-20 00:00:00','2024-04-23 00:00:00',11,10,'904','Завершен');
INSERT INTO "orders" VALUES (5,'G432G6, 20, H542F5, 20','2024-03-17 00:00:00','2024-04-24 00:00:00',2,7,'905','Завершен');
INSERT INTO "pickup_points" VALUES (1,'420151, г. Лесной, ул. Вишневая, 32');
INSERT INTO "pickup_points" VALUES (2,'125061, г. Лесной, ул. Подгорная, 8');
INSERT INTO "pickup_points" VALUES (3,'630370, г. Лесной, ул. Шоссейная, 24');
INSERT INTO "pickup_points" VALUES (4,'400562, г. Лесной, ул. Зеленая, 32');
INSERT INTO "pickup_points" VALUES (5,'614510, г. Лесной, ул. Маяковского, 47');
INSERT INTO "pickup_points" VALUES (6,'410542, г. Лесной, ул. Светлая, 46');
INSERT INTO "pickup_points" VALUES (7,'620839, г. Лесной, ул. Цветочная, 8');
INSERT INTO "pickup_points" VALUES (8,'443890, г. Лесной, ул. Коммунистическая, 1');
INSERT INTO "pickup_points" VALUES (9,'603379, г. Лесной, ул. Спортивная, 46');
INSERT INTO "pickup_points" VALUES (10,'603721, г. Лесной, ул. Гоголя, 41');
INSERT INTO "pickup_points" VALUES (11,'410172, г. Лесной, ул. Северная, 13');
INSERT INTO "pickup_points" VALUES (12,'614611, г. Лесной, ул. Молодежная, 50');
INSERT INTO "pickup_points" VALUES (13,'454311, г.Лесной, ул. Новая, 19');
INSERT INTO "pickup_points" VALUES (14,'660007, г.Лесной, ул. Октябрьская, 19');
INSERT INTO "pickup_points" VALUES (15,'603036, г. Лесной, ул. Садовая, 4');
INSERT INTO "pickup_points" VALUES (16,'394060, г.Лесной, ул. Фрунзе, 43');
INSERT INTO "pickup_points" VALUES (17,'410661, г. Лесной, ул. Школьная, 50');
INSERT INTO "pickup_points" VALUES (18,'625590, г. Лесной, ул. Коммунистическая, 20');
INSERT INTO "pickup_points" VALUES (19,'625683, г. Лесной, ул. 8 Марта');
INSERT INTO "pickup_points" VALUES (20,'450983, г.Лесной, ул. Комсомольская, 26');
INSERT INTO "pickup_points" VALUES (21,'394782, г. Лесной, ул. Чехова, 3');
INSERT INTO "pickup_points" VALUES (22,'603002, г. Лесной, ул. Дзержинского, 28');
INSERT INTO "pickup_points" VALUES (23,'450558, г. Лесной, ул. Набережная, 30');
INSERT INTO "pickup_points" VALUES (24,'344288, г. Лесной, ул. Чехова, 1');
INSERT INTO "pickup_points" VALUES (25,'614164, г.Лесной,  ул. Степная, 30');
INSERT INTO "pickup_points" VALUES (26,'394242, г. Лесной, ул. Коммунистическая, 43');
INSERT INTO "pickup_points" VALUES (27,'660540, г. Лесной, ул. Солнечная, 25');
INSERT INTO "pickup_points" VALUES (28,'125837, г. Лесной, ул. Шоссейная, 40');
INSERT INTO "pickup_points" VALUES (29,'125703, г. Лесной, ул. Партизанская, 49');
INSERT INTO "pickup_points" VALUES (30,'625283, г. Лесной, ул. Победы, 46');
INSERT INTO "pickup_points" VALUES (31,'614753, г. Лесной, ул. Полевая, 35');
INSERT INTO "pickup_points" VALUES (32,'426030, г. Лесной, ул. Маяковского, 44');
INSERT INTO "pickup_points" VALUES (33,'450375, г. Лесной ул. Клубная, 44');
INSERT INTO "pickup_points" VALUES (34,'625560, г. Лесной, ул. Некрасова, 12');
INSERT INTO "pickup_points" VALUES (35,'630201, г. Лесной, ул. Комсомольская, 17');
INSERT INTO "pickup_points" VALUES (36,'190949, г. Лесной, ул. Мичурина, 26');
INSERT INTO "products" VALUES (1,'А112Т4','Прихожая Фаворит 1 1420х2056х352ммм Дуб Делано/Цемент Светлый SV-М 1 шт','шт.',9577.0,1,1,1,10.0,0,'Удивительно функциональная и практичная прихожая Фаворит 1, обладая характерными чертами Скандинавского стиля, выглядит эффектно и способна задать тон интерьеру дома, встречая вас и ваших гостей. ','1.jpg');
INSERT INTO "products" VALUES (2,'G843H5','Прихожая в коридор Твист с зеркалом мебель со шкафами, 120х37х202 см','шт.',8803.0,1,2,1,25.0,9,'Этот стеллаж со шкафом в прихожую комнату станет отличным элементом для вашего интерьера. Мебель для дома обеспечивает удобное хранение перчаток, шапок, зонтов, сумок и других аксессуаров. ','2.jpg');
INSERT INTO "products" VALUES (3,'D325D4','Угловой диван Кромма Инвуд Лайт, серый двухместный диван, Velutto 32','шт.',29125.0,2,3,2,5.0,12,'Угловой диван Инвуд Лайт 2 - стильный и комфортный диван подойдет для комнаты любого размера.','3.jpg');
INSERT INTO "products" VALUES (4,'S432T5','Обувница RIDBERG, с вешалкой, стальная, 170x60x26 см, 5 полок, вместимость до 15 пар','шт.',885.0,2,4,3,15.0,15,'Обувница Ridberg с 5 полками и вешалкой - идеальное решение для организации хранения обуви в прихожей или гардеробной. ','4.jpg');
INSERT INTO "products" VALUES (6,'G432G6','Пуф трансформер кровать раскладушка светло-коричневый велюр','шт.',6149.0,4,3,4,22.0,3,'Пуф трансформер 5в1 представляет собой уникальное сочетание функций, выступая в качестве пуфика, столика, кресла, шезлонга и дополнительного спального места. ','6.jpg');
INSERT INTO "products" VALUES (7,'H542F5','Диван, Прямой диван, диван кровать, Рио симпл механизм Пантограф. Симпл-16','шт.',20708.0,3,3,2,4.0,5,'Диван Рио симпл от "Золотое Руно" - это сочетание комфорта, функциональности и стильного дизайна.','7.jpg');
INSERT INTO "products" VALUES (8,'C346F5','Полка настенная ромб Лофт, черная, 40 см','шт.',2843.0,4,4,5,5.0,4,'Полочки для цветов в стиле лофт. Подойдут как для цветов, так и в качестве декоративного элемента. Полки подойдут для дома, офиса, кафе, ресторана. ​','8.jpg');
INSERT INTO "products" VALUES (9,'F256G6','Стулья для кухни','шт.',4760.0,4,4,6,6.0,2,'Набор из четырех стульев в лофт-дизайне станет любимой мебелью для отдыха и подойдет для взрослых и детей. ','9.jpg');
INSERT INTO "products" VALUES (10,'J532V5','Магнитная полка, для холодильника, металл, 3шт, универсальная, чёрная','шт.',1387.0,4,4,5,8.0,6,'Магнитная полка для холодильника - это удобный и практичный аксессуар, который поможет организовать пространство в вашем доме.','10.jpg');
INSERT INTO "suppliers" VALUES (1,'Стройландия');
INSERT INTO "suppliers" VALUES (2,'Кромма');
INSERT INTO "suppliers" VALUES (3,'ЗолотоеРуно');
INSERT INTO "suppliers" VALUES (4,'KRYLOVMANUFACTURA');
INSERT INTO "suppliers" VALUES (5,'Shka');
INSERT INTO "users" VALUES (1,'Администратор','Никифорова Анна Семеновна','94d5ous@gmail.com','uzWC67');
INSERT INTO "users" VALUES (2,'Администратор','Стелина Евгения Петровна','uth4iz@mail.com','2L6KZG');
INSERT INTO "users" VALUES (3,'Администратор','Никифорова Весения Николаевна','5d4zbu@tutanota.com','rwVDh9');
INSERT INTO "users" VALUES (4,'Менеджер','Сазонов Руслан Германович','ptec8ym@yahoo.com','LdNyos');
INSERT INTO "users" VALUES (5,'Менеджер','Одинцов Серафим Артёмович','1qz4kw@mail.com','gynQMT');
INSERT INTO "users" VALUES (6,'Менеджер','Старикова Елена Павловна','4np6se@mail.com','AtnDjr');
INSERT INTO "users" VALUES (7,'Авторизированный клиент','Степанов Михаил Артёмович','yzls62@outlook.com','JlFRCZ');
INSERT INTO "users" VALUES (8,'Авторизированный клиент','Михайлюк Анна Вячеславовна','1diph5e@tutanota.com','8ntwUp');
INSERT INTO "users" VALUES (9,'Авторизированный клиент','Ситдикова Елена Анатольевна','tjde7c@yahoo.com','YOyhfR');
INSERT INTO "users" VALUES (10,'Авторизированный клиент','Ворсин Петр Евгеньевич','wpmrc3do@tutanota.com','RSbvHv');
COMMIT;
