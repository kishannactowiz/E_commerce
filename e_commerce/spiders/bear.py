
import scrapy
import json
from parsel import Selector
from e_commerce.items import BearItem


class BearHouseSpider(scrapy.Spider):
    name = "bear"
    allowed_domains = ["thebearhouse.com"]

    def start_requests(self):

        sitemaps = [
            "https://thebearhouse.com/sitemap_products_1.xml?from=6106857799836&to=9270832038139",
            "https://thebearhouse.com/sitemap_products_2.xml?from=9270838886651&to=9320696217851",
        ]
        for sitemap in sitemaps:
            yield scrapy.Request(
                url=sitemap,
                callback=self.parse_sitemap
            )


    def parse_sitemap(self, response):

        product_links = response.xpath('//*[local-name()="loc"]/text()').getall()


        product_links = [

            url

            for url in product_links

            if "/products/" in url

            ]


        print("Total products:", len(product_links))


        for url in product_links:

            payload =url.split('/')[-1].split('?')[0]

            print(payload)

            query = f"""
        query productDetails($variantsCursor: String) @inContext(country: IN, language: EN) {{
        product(handle: "{payload}") {{
            id
            handle
            title
            vendor
            availableForSale
            onlineStoreUrl
            tags
            publishedAt

            priceRange {{
                maxVariantPrice {{ amount }}
                minVariantPrice {{ amount }}
            }}

            featuredImage {{ id url }}

            options {{
                id
                name
                values
                optionValues {{ id name }}
            }}

            images(first: 250) {{
                nodes {{ id url altText }}
            }}

            variants(first: 250, after: $variantsCursor) {{
                nodes {{
                    id
                    availableForSale

                    compareAtPrice {{
                        currencyCode
                        amount
                    }}

                    selectedOptions {{
                        name
                        value
                    }}

                    currentlyNotInStock

                    featured_image: image {{
                        id
                        src: url
                        altText
                    }}

                    price {{
                        currencyCode
                        amount
                    }}

                    title
                    sku
                }}

                pageInfo {{
                    hasNextPage
                    endCursor
                }}
            }}

            compareAtPriceRange {{
                maxVariantPrice {{ amount }}
                minVariantPrice {{ amount }}
            }}
        }}
        }}
        """

            json_data = {
            "query": query,
            "variables": {}
        }

            api = 'https://thebearhouse.com/api/2025-10/graphql.json'

            yield scrapy.Request(
            url=api,
            method="POST",
            body=json.dumps(json_data),
            # headers={
            #     "User-Agent": "Mozilla/5.0",
            #     "Content-Type": "application/json",
            #     "Accept": "application/json",
            #     "Referer": "https://thebearhouse.com/"
            # },
            callback=self.parse_product
        )



    def parse_product(self,response):
        data=response.json()
        with open('clean.json','w',encoding='utf-8') as f:
            json.dump(data,f,indent=4,default=str)
        product=(data.get("data") or {}).get("product") or {}

        url=product.get("onlineStoreUrl")
        product_title=product.get("title")
        product_id=(product.get("id") or "").split("/")[-1]
        tages=product.get("tags") or []
        vendor=product.get("vendor")

        price_range=product.get("priceRange") or {}
        min_price=float(((price_range.get("minVariantPrice") or {}).get("amount") or 0))
        max_price=float(((price_range.get("maxVariantPrice") or {}).get("amount") or 0))

        images=[i.get("url") for i in (product.get("images") or {}).get("nodes",[]) if i.get("url")]

        varients=[]
        for v in (product.get("variants") or {}).get("nodes",[]):
            selected="".join(str(o.get("value") or "") for o in (v.get("selectedOptions") or []))
            compare=v.get("compareAtPrice") or {}
            varients.append({
                "avalible_for_sale":v.get("availableForSale"),
                "price":float(compare.get("amount") or 0),
                "selected_option":selected,
                "out_of_stock":v.get("currentlyNotInStock"),
                "sku":v.get("sku")
            })

        temp_data={
            "url":url,
            "product_title":product_title,
            "product_id":product_id,
            "tages":tages,
            "vendor":vendor,
            "min_price":min_price,
            "max_price":max_price,
            "images":images,
            "varients":varients
        }

        if not url:
            return

        yield scrapy.Request(
            url=url,
            headers={
            "User-Agent":"Mozilla/5.0",
            "Referer":"https://thebearhouse.com/"},
            callback=self.full_parser,
            cb_kwargs=temp_data
        )
    
    def full_parser(self, response, **temp_data):
        selector = Selector(response.text)

        main_div = selector.xpath("//div[contains(@class,'product-block--tab')]")
        meta_information = {}

        for i in main_div:
            k = i.xpath(".//button[contains(@class,'collapsible--auto-height')]/text()").get()

            if not k:
                continue
            k = k.replace(":", "").strip()
            if k == 'Description':
                v = {}
                for j in i.xpath(".//div[contains(@class,'collapsible-content__inner')]//li"):
                    key = j.xpath(".//strong//text()").get()
                    if not key:
                        continue
                    key = key.replace(":", "").strip()
                    all_text = j.xpath(".//text()").getall()
                    all_text = [t.strip() for t in all_text if t.strip()]

                    val = " ".join(all_text)
                    val = val.replace(key, "", 1).replace(":", "").strip()
                    v[key] = val

                meta_information[k] = v
            elif k == 'Shipping information':
                v = [
                    " ".join(j.xpath(".//text()").getall()).strip()
                    for j in i.xpath(".//div[contains(@class,'collapsible-content__inner')]//p")
                    if j.xpath(".//text()").get()
                ]
                meta_information[k] = v

            elif k == 'Manufactured & Marketed by':
                v = [
                    " ".join(j.xpath(".//text()").getall()).strip()
                    for j in i.xpath(".//div[contains(@class,'collapsible-content__inner')]//p")
                    if j.xpath(".//text()").get()
                ]
                meta_information[k] = v

        temp_data['meta_info'] = meta_information
        item = BearItem()

        item['store'] = 'bear_house'
        item['url'] = temp_data.get('url')
        item['product_title'] = temp_data.get('product_title')
        item['product_id'] = temp_data.get('product_id')
        item['tages'] = temp_data.get('tages')
        item['vendor'] = temp_data.get('vendor')
        item['min_price'] = temp_data.get('min_price')
        item['max_price'] = temp_data.get('max_price')
        item['images'] = temp_data.get('images')
        item['varients'] = temp_data.get('varients')
        item['meta_info'] = temp_data.get('meta_info')

        yield item

