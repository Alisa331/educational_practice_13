-- "order" определение

CREATE TABLE "order" (
	articul INTEGER NOT NULL,
	"data" TEXT NOT NULL,
	data_dostavki TEXT NOT NULL,
	pvz INTEGER NOT NULL,
	"user" INTEGER NOT NULL,
	code INTEGER NOT NULL,
	status TEXT NOT NULL,
	id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT, kolvo INTEGER NOT NULL,
	CONSTRAINT order_PVZ_FK FOREIGN KEY (pvz) REFERENCES PVZ(id) ON DELETE CASCADE ON UPDATE CASCADE,
	CONSTRAINT order_tovar_FK FOREIGN KEY (articul) REFERENCES tovar(articul) ON DELETE CASCADE ON UPDATE CASCADE,
	CONSTRAINT order_user_FK FOREIGN KEY ("user") REFERENCES "user"(login) ON DELETE CASCADE ON UPDATE CASCADE
);

-- PVZ определение

CREATE TABLE PVZ (
	id INTEGER NOT NULL PRIMARY KEY AUTOINCREMENT,
	adres TEXT NOT NULL
);

-- tovar определение

CREATE TABLE tovar (
	articul TEXT NOT NULL,
	name TEXT NOT NULL,
	edIzm TEXT NOT NULL,
	price REAL NOT NULL,
	postav TEXT NOT NULL,
	proizv TEXT NOT NULL,
	category TEXT NOT NULL,
	sale REAL NOT NULL,
	kolvo INTEGER NOT NULL,
	description TEXT NOT NULL, photo TEXT,
	CONSTRAINT tovar_pk PRIMARY KEY (articul)
);

-- "user" определение

CREATE TABLE "user" (
	login TEXT NOT NULL,
	FIO TEXT NOT NULL,
	"Role" TEXT NOT NULL,
	Password TEXT NOT NULL,
	CONSTRAINT user_pk PRIMARY KEY (login)
);