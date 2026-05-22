from itemadapter import ItemAdapter
import mysql.connector
import json

from e_commerce.items import (
    BearItem,
    SnitchItem,
    SouldStoreItem
)


class ECommercePipeline:

    def open_spider(self, spider):

        self.conn = mysql.connector.connect(
            host="localhost",
            user="root",
            password="actowiz",
            database="E_commerce"
        )

        self.cur = self.conn.cursor()
# create table schema for all table
        common_schema = """
        (
            id INT AUTO_INCREMENT PRIMARY KEY,
            product_id VARCHAR(255) UNIQUE,
            product_title VARCHAR(255),
            product_url VARCHAR(500),
            vendor VARCHAR(255),
            category VARCHAR(255),
            description LONGTEXT,
            sku VARCHAR(255),
            size JSON,
            color VARCHAR(255),
            price FLOAT,
            max_price FLOAT,
            rating FLOAT,
            tags JSON,
            images JSON,
            variants JSON,
            meta_info JSON,
            product_details LONGTEXT,
            artist_details LONGTEXT,
            source VARCHAR(100),
            created_at TIMESTAMP
            DEFAULT CURRENT_TIMESTAMP
        )
        """

        self.cur.execute(f"CREATE TABLE IF NOT EXISTS bear_product_1 {common_schema}")
        self.cur.execute(f"CREATE TABLE IF NOT EXISTS snitch_product_1 {common_schema}")
        self.cur.execute(f"CREATE TABLE IF NOT EXISTS souled_store_product_1 {common_schema}")

        self.conn.commit()

        self.bear_products = []
        self.snitch_products = []
        self.souled_products = []

    
    # INSERT FUNCTION
    def insert_data(self, table_name, data):

        query = f"""
        INSERT IGNORE INTO {table_name}
        (

        product_id,
        product_title,
        product_url,
        vendor,
        category,
        description,
        sku,
        size,
        color,
        price,
        max_price,
        rating,
        tags,
        images,
        variants,
        meta_info,
        product_details,
        artist_details,
        source
        )

        VALUES(

        %s,%s,%s,
        %s,%s,

        %s,

        %s,%s,%s,

        %s,%s,

        %s,

        %s,%s,%s,

        %s,

        %s,%s,

        %s

        )
        """

        try:

            self.cur.executemany(query,data)
            self.conn.commit()

        except Exception as e:

            self.conn.rollback()

            print(e)

    # PROCESS ITEM
    def process_item(self, item, spider):
        # BEARHOUSE

        if isinstance(item, BearItem):
            self.bear_products.append(

                (

                    item.get('product_id'),
                    item.get('product_title'),
                    item.get('url'),

                    item.get('vendor'),
                    None,

                    None,

                    None,
                    None,
                    None,

                    item.get('min_price'),
                    item.get('max_price'),

                    None,

                    json.dumps(item.get('tags',[])),

                    json.dumps(item.get('images',[])),

                    json.dumps(item.get('variants',[])),

                    json.dumps(item.get('meta_info',{})),

                    None,
                    None,

                    "bearhouse"

                )

            )

            if len(self.bear_products) >= 100:

                self.insert_data(
                    "bear_product_1",
                    self.bear_products
                )
                self.bear_products.clear()
            return item

        # SNITCH

        elif isinstance(item,SnitchItem):
            self.snitch_products.append(
                (

                    item.get('productID'),
                    item.get('name'),
                    item.get('url'),

                    None,
                    None,

                    item.get(
                        'description'
                    ),

                    item.get('sku'),

                    json.dumps(item.get('size',[])),
                    item.get('color'),
                    item.get('price'),
                    item.get('highPrice'),
                    item.get('rating'),
                    None,
                    json.dumps(item.get('image',[])),
                    None,
                    None,
                    None,
                    None,

                    "snitch"
                )
            )
            if len(self.snitch_products) >= 100:

                self.insert_data("snitch_product_1",self.snitch_products)
                self.snitch_products.clear()

            return item

        # SOULED STORE

        elif isinstance(item,SouldStoreItem):
            self.souled_products.append(

                (
                    item.get('product_id'),
                    item.get('name'),
                    None,
                    None,
                    item.get('category'),
                    item.get('description'),
                    None,
                    None,
                    item.get('color'),
                    item.get('price'),
                    None,
                    None,
                    None,
                    json.dumps(item.get('images',[])),

                    json.dumps(item.get('variants',[])),
                    None,
                    item.get('product_details'),
                    item.get('artist_details'),

                    "souledstore"
                )
            )

            if len( self.souled_products) >= 100:
                self.insert_data("souled_store_product_1",self.souled_products)
                self.souled_products.clear()

            return item
    # CLOSE SPIDER

    def close_spider(self,spider):

        if self.bear_products:

            self.insert_data("bear_product_1",self.bear_products)

        if self.snitch_products:

            self.insert_data("snitch_product_1",self.snitch_products)

        if self.souled_products:

            self.insert_data("souled_store_product_1",self.souled_products)
        self.conn.commit()
        self.cur.close()
        self.conn.close()







































# # Define your item pipelines here
# #
# # Don't forget to add your pipeline to the ITEM_PIPELINES setting
# # See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# # useful for handling different item types with a single interface
# from itemadapter import ItemAdapter
# import mysql.connector
# from e_commerce.items import BearItem,SnitchItem,SouldStoreItem
# import json
# class ECommercePipeline:

#     def open_spider(self,spider):
#         self.conn = mysql.connector.connect(
#             host="localhost",
#             user="root",
#             password="actowiz",
#             database="E_commerce"
#         )

#         self.cur = self.conn.cursor()

#         self.cur.execute("""
#             CREATE TABLE IF NOT EXISTS bear_product(
#                 id INT AUTO_INCREMENT PRIMARY KEY,
#                 product_title varchar(255),
#                 product_url varchar(500),
#                 product_id varchar(50),
#                 vendor varchar(255),
#                 price FLOAT(10,2),
#                 max_price decimal(10,2),
#                 tags json,
#                 images json,
#                 variants json,
#                 meta_info json       
#             )
#         """)

#         self.cur.execute("""
#             CREATE TABLE IF NOT EXISTS snitch_product (
#                 id INT AUTO_INCREMENT PRIMARY KEY,
#                 product_id BIGINT,
#                 product_title VARCHAR(255),
#                 description TEXT,
#                 sku VARCHAR(255),
#                 size VARCHAR(255),
#                 color VARCHAR(255),
#                 price DECIMAL(10,2),
#                 high_price DECIMAL(10,2),
#                 rating FLOAT,
#                 images JSON,
#             )
#         """)
        
        
#         self.cur.execute("""
#             CREATE TABLE IF NOT EXISTS sould_store_product (
#                 id INT AUTO_INCREMENT PRIMARY KEY,
#                 product_id VARCHAR(255),
#                 name TEXT,
#                 category VARCHAR(255),
#                 color VARCHAR(255),
#                 description LONGTEXT,
#                 product_details LONGTEXT,
#                 artist_details LONGTEXT,
#                 price FLOAT,
#                 images JSON,
#                 variants JSON
#             )
#         """)

#         self.conn.commit()

#         self.bear_products = []
#         self.snitch_products = []
#         self.sould_store_products = []


#     def insert_bear_product_data(self,data):
#         query = "INSERT INTO bear_product (product_title, product_url, product_id, vendor, min_price, max_price, tags, images, variants, meta_info) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"
#         self.cur.executemany(query,data)
#         self.conn.commit()

#     def insert_snitch_product_data(self,data):
#         query = """INSERT INTO snitch_product (
#             product_id,
#             name,
#             description,
#             sku,
#             size,
#             color,
#             price,
#             high_price,
#             rating,
#             images
#         )
#         VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"""

#         self.cur.executemany(query,data)
#         self.conn.commit()

#     def insert_sould_store_products(self,data):
#         query = "INSERT INTO sould_store_product (product_id,name,category,color,description,product_details,artist_details,price,images,variants) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)"
#         self.cur.executemany(query,data)
#         self.conn.commit()





#     def process_item(self, item, spider):
#         if isinstance(item,BearItem):
#             self.bear_products.append((
#                 item['product_title'],
#                 item['url'],
#                 item['product_id'],
#                 item['vendor'],
#                 item['min_price'],
#                 item['max_price'],
#                 json.dumps(item['tages']),
#                 json.dumps(item['images']),
#                 json.dumps(item['varients']),
#                 json.dumps(item['meta_info']),
#             ))

#             if len(self.bear_products) >= 100:
#                 self.insert_bear_product_data(self.bear_products)
#                 self.bear_products.clear()
#             return item
#         elif isinstance(item,SnitchItem):
#             self.snitch_products.append((
#                 item['productID'],
#                 item['name'],
#                 item['description'],
#                 item['sku'],
#                 item['size'],
#                 item['color'],
#                 item['price'],
#                 item['highPrice'],
#                 item['rating'],
#                 json.dumps(item['image'])
#             ))

#             if len(self.snitch_products) >= 100:
#                 self.insert_snitch_product_data(self.snitch_products)
#                 self.snitch_products.clear()

#         elif isinstance(item,SouldStoreItem):
#             self.sould_store_products.append((
#                 item['product_id'],
#                 item['name'],
#                 item['category'],
#                 item['color'],
#                 item['description'],
#                 item['product_details'],
#                 item['artist_details'],
#                 item['price'],
#                 json.dumps(item['images']),
#                 json.dumps(item['variants'])
#             ))

#             if len(self.sould_store_products) >= 100:
#                 self.insert_sould_store_products(self.sould_store_products)
#                 self.sould_store_products.clear()
#             return item


#     def close_spider(self,spider):

#         if self.bear_products:
#             self.insert_bear_product_data(self.bear_products)
#         if self.snitch_products:
#             self.insert_snitch_product_data(self.snitch_products)
#         if self.sould_store_products:
#             self.insert_sould_store_products(self.sould_store_products)
#         self.cur.close()
#         self.conn.close()