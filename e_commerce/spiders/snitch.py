import scrapy
import json
from ..items import SnitchItem

class ProductSpider(scrapy.Spider):
    name = "product"
    allowed_domains = ["snitch.com"]
    start_urls = ["https://www.snitch.com/men-t-shirts/self-design-polo-regular-fit-100-cotton-t-shirt-4pl132-01/9235524714658/buy"]

    def parse(self, response):
        scripts = response.xpath('//script[@type="application/ld+json"]/text()').getall()
        json_data=None
        for script in scripts:
            script  = json.loads(script)
            if script.get("@type") == "Product" : 
                json_data = script
       
        product_data =[]
        ItemData = SnitchItem()
        if json_data:
            ItemData["productID"] = json_data.get("productID")
            ItemData["name"] = json_data.get("name")
            ItemData['url'] = json_data.get("url")
            ItemData["description"] = json_data.get("description")
            ItemData["sku"] = json_data.get("sku")
            ItemData["size"] = json_data.get("size")
            ItemData["color"] = json_data.get("color")
            ItemData["price"] = json_data.get("offers").get("price")
            ItemData["highPrice"] = json_data.get("offers").get("highPrice")
            ItemData["rating"] = json_data.get("aggregateRating",{}).get("ratingValue")
            ItemData["image"] = json_data.get("image")

            yield ItemData
            
        
