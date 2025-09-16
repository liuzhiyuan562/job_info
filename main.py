# import requests
# from bs4 import BeautifulSoup
# import json
# from datetime import datetime

# class HustJobInfo:
#     def __init__(self):
#         self.url = "https://job.hust.edu.cn/searchJob.jspx?fbsj=&q=&type=2"
#         pass
#     def get_hust_job_info(self,url=None):
#         # 目标URL（当前页面为“武汉”关键词的招聘信息第3页，可根据需求修改参数）
#         if url is None:
#             url = self.url

#         # 模拟浏览器请求头（关键，避免被识别为爬虫）
#         headers = {
#             "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
#             "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
#             "Accept-Language": "zh-CN,zh;q=0.9",
#             "Referer": "https://job.hust.edu.cn/",
#             "Connection": "keep-alive"
#         }

#         try:
#             # 发送请求并验证响应状态
#             response = requests.get(url, headers=headers, timeout=15)
#             response.raise_for_status()  # 若状态码非200，抛出异常
#             response.encoding = "utf-8"  # 强制指定编码（避免中文乱码）

#             # 解析HTML
#             soup = BeautifulSoup(response.text, "html.parser")

#             # 1. 定位招聘信息表格（页面有2个fdhy_tb002表格，第二个才是招聘列表）
#             job_tables = soup.find_all("table", class_="fdhy_tb002")
#             if len(job_tables) < 2:
#                 print("未找到招聘信息表格")
#                 return []
#             target_table = job_tables[1]  # 第二个表格为招聘数据

#             # 2. 提取表格中的招聘行（跳过表头行：第一行<tr>是“招聘信息/发布时间”表头）
#             job_rows = target_table.find_all("tr")[1:]  # 从第2行开始是数据
#             if not job_rows:
#                 print("表格中无招聘数据")
#                 return []

#             # 3. 遍历每行，提取关键信息
#             job_list = []
#             base_domain = "https://job.hust.edu.cn"  # 基础域名（用于拼接相对路径）

#             for row in job_rows:
#                 # 提取第一个<td>（包含招聘标题和链接）
#                 title_td = row.find("td")
#                 if not title_td:
#                     continue  # 跳过异常行

#                 # 提取详情链接和标题（第二个<a>标签才是详情链接，第一个是“招聘信息”分类链接）
#                 a_tags = title_td.find_all("a")
#                 if len(a_tags) < 2:
#                     continue  # 跳过无详情链接的行

#                 detail_a = a_tags[1]
#                 job_title = detail_a.get_text(strip=True)  # 招聘标题（如公司名/岗位名）
#                 relative_url = detail_a.get("href", "")  # 相对路径（如“/zpinfo1/2312207.htm”）
#                 job_url = f"{base_domain}{relative_url}" if relative_url.startswith("/") else relative_url  # 拼接完整URL

#                 # 提取第二个<td>（发布时间，格式如“[2025-09-04]”）
#                 date_td = row.find_all("td")[1] if len(row.find_all("td")) >= 2 else None
#                 if not date_td:
#                     job_date = ""
#                 else:
#                     # 清洗日期：去掉前后的“[]”并.strip()
#                     job_date = date_td.get_text(strip=True).replace("[", "").replace("]", "")

#                 # 组装单条招聘信息
#                 job_info = {
#                     "job_title": job_title,  # 招聘标题（公司名/岗位名称）
#                     "publish_date": job_date,  # 发布日期（格式：2025-09-04）
#                     "detail_url": job_url,  # 详情页完整URL
#                     "scraped_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")  # 爬取时间（便于追溯）
#                 }
#                 job_list.append(job_info)

#             return job_list

#         except requests.exceptions.RequestException as e:
#             print(f"请求失败：{str(e)}")
#             return []
#         except Exception as e:
#             print(f"解析数据失败：{str(e)}")
#             return []


#     def save_to_json(self, data, filename="hust_wuhan_jobs.json"):
#         """将招聘信息保存为JSON文件（缩进2格，中文不转义）,
#         文件中的内容不删除，按照detail_url作为唯一标识，如果有相同的，进行更新，没有的话添加，
#         并按发布日期降序排序，文件中将所有去重后的数据保存"""
#         if not data:
#             print("无数据可保存")
#             return

#         with open(filename, "r+", encoding="utf-8") as f:
#             try:
#                 existing_data = json.load(f)
#             except json.JSONDecodeError:
#                 existing_data = []

#             # 使用detail_url作为唯一标识进行去重和更新
#             existing_urls = {item["detail_url"]: item for item in existing_data}
#             for job in data:
#                 existing_urls[job["detail_url"]] = job  # 更新或添加

#             # 转回列表并按发布日期降序排序
#             unique_data = list(existing_urls.values())
#             unique_data.sort(key=lambda x: x.get("publish_date", ""), reverse=True)

#             # 写回文件
#             f.seek(0)
#             json.dump(unique_data, f, ensure_ascii=False, indent=2)
#             f.truncate()  # 截断文件，防止旧数据残留


# if __name__ == "__main__":
#     print("开始爬取华中科技大学就业网-武汉地区招聘信息...")
#     scraper = HustJobInfo()
#     jobs_data = scraper.get_hust_job_info()
#     scraper.save_to_json(jobs_data)



import requests
from bs4 import BeautifulSoup
import json
import os
import time
from datetime import datetime
from urllib.parse import urlparse


class HustJobInfo:
    def __init__(self):
        self.list_url = ["https://job.hust.edu.cn/searchJob.jspx?fbsj=&q=&type=2"]  # 列表页默认URL
        self.detail_folder = "hust_job_details"  # 详情文件统一存放文件夹
        self.detail_folder_wuhan = "hust_job_details_wuhan"  # 武汉地区详情文件存放文件夹
        self.detail_folder_shiyebian = "hust_job_details_shiyebian"  # 事业编详情文件存放文件夹
        self.detail_folder_guoqi = "hust_job_details_guoqi"  # 国企详情文件存放文件夹
        self.detail_folder_wuhan_guoqi = "hust_job_details_wuhan_guoqi"  # 武汉国企详情文件存放文件夹
        # 初始化：创建详情文件夹（不存在则创建）
        self._init_detail_folder()

    def _init_detail_folder(self):
        """初始化详情文件存放文件夹，不存在则创建"""
        if not os.path.exists(self.detail_folder):
            os.makedirs(self.detail_folder)
            print(f"已创建详情文件存放文件夹：{self.detail_folder}")
        if not os.path.exists(self.detail_folder_wuhan):
            os.makedirs(self.detail_folder_wuhan)
            print(f"已创建武汉地区详情文件存放文件夹：{self.detail_folder_wuhan}")
        if not os.path.exists(self.detail_folder_shiyebian):
            os.makedirs(self.detail_folder_shiyebian)
            print(f"已创建事业编详情文件存放文件夹：{self.detail_folder_shiyebian}")
        if not os.path.exists(self.detail_folder_guoqi):
            os.makedirs(self.detail_folder_guoqi)
            print(f"已创建国企详情文件存放文件夹：{self.detail_folder_guoqi}")
        if not os.path.exists(self.detail_folder_wuhan_guoqi):
            os.makedirs(self.detail_folder_wuhan_guoqi)
            print(f"已创建武汉国企详情文件存放文件夹：{self.detail_folder_wuhan_guoqi}")

    def get_hust_job_info(self, url=None):
        """原列表页爬取方法：获取招聘信息列表（含详情URL）"""
        if url is None:
            url = self.list_url

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9",
            "Referer": "https://job.hust.edu.cn/",
            "Connection": "keep-alive"
        }
        job_list = []
        for url in self.list_url:
            try:
                response = requests.get(url, headers=headers, timeout=15)
                response.raise_for_status()
                response.encoding = "utf-8"
                soup = BeautifulSoup(response.text, "html.parser")

                # 定位招聘列表表格
                job_tables = soup.find_all("table", class_="fdhy_tb002")
                if len(job_tables) < 2:
                    print("未找到招聘信息表格")
                    return []
                target_table = job_tables[1]
                job_rows = target_table.find_all("tr")[1:]
                if not job_rows:
                    print("表格中无招聘数据")
                    return []

                # 提取列表页基础信息（含详情URL）
                
                base_domain = "https://job.hust.edu.cn"
                for row in job_rows:
                    title_td = row.find("td")
                    if not title_td:
                        continue
                    a_tags = title_td.find_all("a")
                    if len(a_tags) < 2:
                        continue

                    detail_a = a_tags[1]
                    job_title = detail_a.get_text(strip=True)
                    relative_url = detail_a.get("href", "")
                    detail_url = f"{base_domain}{relative_url}" if relative_url.startswith("/") else relative_url
                    date_td = row.find_all("td")[1] if len(row.find_all("td")) >= 2 else None
                    publish_date = date_td.get_text(strip=True).replace("[", "").replace("]", "") if date_td else ""

                    job_list.append({
                        "job_title": job_title,
                        "publish_date": publish_date,
                        "detail_url": detail_url,
                        "scraped_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    })

            except requests.exceptions.RequestException as e:
                print(f"列表页请求失败：{str(e)}")
                return []
            except Exception as e:
                print(f"列表页解析失败：{str(e)}")
                return []
        return job_list

    def get_job_detail(self, detail_url):
        """更新：新增“行政区划、经济类型、单位性质、单位行业”提取"""
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
            "Referer": "https://job.hust.edu.cn/searchJob.jspx",
            "Connection": "keep-alive"
        }

        try:
            # time.sleep(1)
            response = requests.get(detail_url, headers=headers, timeout=20)
            response.raise_for_status()
            response.encoding = "utf-8"
            soup = BeautifulSoup(response.text, "html.parser")

            # -------------------------- 新增：提取单位基础信息表格 --------------------------
            # 定位目标表格：border="0"、包含“行政区划”关键词（匹配用户提供的HTML结构）
            unit_info_table = None
            # 遍历所有border="0"的表格，找到包含“行政区划”的表格
            all_border0_tables = soup.find_all("table", border="0")
            for table in all_border0_tables:
                if "行政区划" in table.get_text():
                    unit_info_table = table
                    break

            # 初始化单位基础信息字段
            administrative_division = ""  # 行政区划
            economic_type = ""             # 经济类型
            unit_nature = ""               # 单位性质
            unit_industry = ""             # 单位行业

            # 解析表格数据（若找到目标表格）
            if unit_info_table:
                # 遍历表格的所有行（tr）
                info_rows = unit_info_table.find_all("tr")
                for row in info_rows:
                    # 每行包含2个单元格（td），每个td对应一个字段
                    info_tds = row.find_all("td")
                    for td in info_tds:
                        # 提取字段名（<strong>标签内的文本，如“行政区划：”）
                        strong_tag = td.find("strong")
                        if not strong_tag:
                            continue
                        field_name = strong_tag.get_text(strip=True)
                        # 提取字段值（<span>标签内的文本，如“安徽省合肥市蜀山区”）
                        span_tag = td.find("span", style="font-weight:lighter;")
                        field_value = span_tag.get_text(strip=True) if span_tag else ""

                        # 匹配字段名并赋值
                        if "行政区划" in field_name:
                            administrative_division = field_value
                        elif "经济类型" in field_name:
                            economic_type = field_value
                        elif "单位性质" in field_name:
                            unit_nature = field_value
                        elif "单位行业" in field_name:
                            unit_industry = field_value
            # -------------------------- 单位基础信息表格提取结束 --------------------------

            # 【原有逻辑保留】提取公司名称、完整招聘内容等
            company_name = ""
            title_div = soup.find("div", class_="title") or soup.find("h1")
            if title_div:
                company_name = title_div.get_text(strip=True).replace("招聘信息", "").strip()

            content_div = soup.find("div", class_="content") or soup.find("div", id="content")
            job_content = ""
            if content_div:
                job_content = "\n".join([p.get_text(strip=True) for p in content_div.find_all("p") if p.get_text(strip=True)])
                if not job_content:
                    job_content = content_div.get_text(strip=True).replace("\n\n", "\n").replace("  ", " ")

            # 【原有逻辑保留】拆分招聘岗位、要求等字段
            recruitment_positions = ""
            job_requirements = ""
            work_location = ""
            contact_info = ""
            deadline = ""
            content_lines = job_content.split("\n")
            for line in content_lines:
                if "招聘岗位" in line or "招聘职位" in line:
                    recruitment_positions += line + "\n"
                elif "要求" in line or "条件" in line:
                    job_requirements += line + "\n"
                elif "地点" in line or "地址" in line:
                    work_location += line + "\n"
                elif "联系" in line or "电话" in line or "邮箱" in line:
                    contact_info += line + "\n"
                elif "截止" in line or "日期" in line:
                    deadline += line + "\n"

            # 【新增】将单位基础信息加入详情数据
            detail_data = {
                "detail_url": detail_url,
                "company_name": company_name.strip(),
                # 新增的单位基础信息字段
                "administrative_division": administrative_division,  # 行政区划
                "economic_type": economic_type,                      # 经济类型
                "unit_nature": unit_nature,                          # 单位性质
                "unit_industry": unit_industry,                      # 单位行业
                # 原有字段保留
                "recruitment_positions": recruitment_positions.strip(),
                "job_requirements": job_requirements.strip(),
                "work_location": work_location.strip(),
                "contact_info": contact_info.strip(),
                "deadline": deadline.strip(),
                "full_content": job_content,
                "detail_scraped_time": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            }
            return detail_data

        except requests.exceptions.RequestException as e:
            print(f"详情页请求失败（{detail_url}）：{str(e)}")
            return None
        except Exception as e:
            print(f"详情页解析失败（{detail_url}）：{str(e)}")
            return None

    def save_job_detail(self, detail_data):
        """新增：将单条详情数据保存为JSON文件，统一存放于detail_folder文件夹"""
        if not detail_data or not detail_data.get("detail_url"):
            print("无效的详情数据，跳过保存")
            return

        try:
            # 1. 生成唯一文件名（用详情URL中的ID，如2322209，避免特殊字符）
            url_path = urlparse(detail_data["detail_url"]).path  # 提取路径：/zpinfo1/2322209.htm
            file_id = url_path.split("/")[-1].replace(".htm", "")  # 提取ID：2322209
            # 若ID提取失败，用公司名称（处理特殊字符）
            if not file_id:
                company_name = detail_data.get("company_name", "unknown_company").replace("/", "_").replace(":", "_").replace("*", "_")
                file_id = company_name
            filename = f"{self.detail_folder}/{file_id}_job_detail.json"

            # 2. 检查是否已保存，已保存则更新，未保存则新增
            if os.path.exists(filename):
                with open(filename, "r", encoding="utf-8") as f:
                    existing_detail = json.load(f)
                # 合并新数据（保留原数据，更新新字段）
                existing_detail.update(detail_data)
                detail_data = existing_detail

            # 3. 保存JSON文件
            with open(filename, "w", encoding="utf-8") as f:
                json.dump(detail_data, f, ensure_ascii=False, indent=2)
            print(f"详情文件已保存：{filename}")

        except Exception as e:
            print(f"详情文件保存失败（{detail_data.get('detail_url')}）：{str(e)}")

    def save_to_json(self, data, filename="hust_job_list.json"):
        """原有：保存列表页汇总数据（去重+按日期排序）"""
        if not data:
            print("无列表数据可保存")
            return

        with open(filename, "r+", encoding="utf-8") as f:
            try:
                existing_data = json.load(f)
            except json.JSONDecodeError:
                existing_data = []

            # 按detail_url去重并更新
            existing_urls = {item["detail_url"]: item for item in existing_data}
            for job in data:
                existing_urls[job["detail_url"]] = job
            unique_data = list(existing_urls.values())
            # 按发布日期降序排序（空日期放最后）
            unique_data.sort(key=lambda x: x.get("publish_date", "") or "1970-01-01", reverse=True)

            # 写回文件
            f.seek(0)
            json.dump(unique_data, f, ensure_ascii=False, indent=2)
            f.truncate()
        print(f"列表汇总文件已更新：{filename}（共{len(unique_data)}条数据）")

    def crawl_all(self, list_url=None, pages=1):
        """新增：一键爬取列表+详情（主入口方法）"""
        print("=" * 50)
        print("开始爬取华中科技大学就业网招聘信息（列表+详情）")
        print("=" * 50)
        for i in range(2, pages+1):
            paged_url = f"https://job.hust.edu.cn/searchJob_{i}.jspx?fbsj=&q=&type=2"
            self.list_url.append(paged_url)

        # 1. 爬取列表页数据
        job_list = self.get_hust_job_info(self.list_url)
        if not job_list:
            print("未获取到列表数据，终止爬取")
            return
        # 保存列表汇总数据
        self.save_to_json(job_list)

        # 2. 批量爬取详情页并保存
        print(f"\n开始处理{len(job_list)}条详情链接...")
        for idx, job in enumerate(job_list, 1):
            detail_url = job["detail_url"]
            print(f"\n{idx}/{len(job_list)} 处理详情页：{detail_url}")
            detail_data = self.get_job_detail(detail_url)
            if detail_data:
                # 关联列表页信息（如发布日期、标题）
                detail_data.update({
                    "job_title": job["job_title"],
                    "publish_date": job["publish_date"]
                })
                self.save_job_detail(detail_data)
            else:
                print(f"跳过无效详情页：{detail_url}")

        print("\n" + "=" * 50)
        print("爬取完成！汇总文件：hust_job_list.json，详情文件：./hust_job_details/")
        print("=" * 50)

    def process_job_detail(self):
        """
        对于job_details文件夹中的所有JSON文件，进行批量处理，
        首先判断'administrative_division'里面是否包含 江岸区、江汉区、硚口区、汉阳区、武昌区、青山区、洪山区，蔡甸区、江夏区、黄陂区、新洲区、东西湖区、汉南区，武汉，如果包含，将该文件复制到hust_job_details_wuhan文件夹中，文件名设置为 '{job_title}_job_detail.json'，
        如果不包含，判断full_content里面是否包含 江岸区、江汉区、硚口区、汉阳区、武昌区、青山区、洪山区，蔡甸区、江夏区、黄陂区、新洲区、东西湖区、汉南区，武汉，如果包含，将该文件复制到hust_job_details_wuhan文件夹中，文件名设置为 '{job_title}_job_detail.json'，
        """
        for filename in os.listdir(self.detail_folder):
            if filename.endswith("_job_detail.json"):
                filepath = os.path.join(self.detail_folder, filename)
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        detail_data = json.load(f)
                    admin_div = detail_data.get("administrative_division", "")
                    full_content = detail_data.get("full_content", "")
                    job_title = detail_data.get("job_title", "unknown_job").replace("/", "_").replace(":", "_").replace("*", "_")
                    # 判断是否包含武汉各区关键词
                    wuhan_keywords = ["江岸区", "江汉区", "硚口区", "汉阳区", "武昌区", "青山区", "洪山区", "蔡甸区", "江夏区", "黄陂区", "新洲区", "东西湖区", "汉南区", "武汉"]
                    if any(keyword in admin_div for keyword in wuhan_keywords) or any(keyword in full_content for keyword in wuhan_keywords):
                        # 复制文件到hust_job_details_wuhan文件夹
                        new_filename = f"{job_title}_job_detail.json"
                        new_filepath = os.path.join(self.detail_folder_wuhan, new_filename)
                        with open(new_filepath, "w", encoding="utf-8") as nf:
                            json.dump(detail_data, nf, ensure_ascii=False, indent=2)
                        print(f"已复制至武汉文件夹：{new_filepath}")
                except Exception as e:
                    print(f"处理文件失败（{filepath}）：{str(e)}")

    def process_job_detail_shiyebian(self):
        """
        对于job_details文件夹中的所有JSON文件，进行批量处理，
        首先判断'administrative_division'里面是否包含 事业编，如果包含，将该文件复制到hust_job_details_shiyebian文件夹中，文件名设置为 '{job_title}_job_detail.json'，
        如果不包含，判断full_content里面是否包含 事业编，如果包含，将该文件复制到hust_job_details_shiyebian文件夹中，文件名设置为 '{job_title}_job_detail.json'，
        """
        for filename in os.listdir(self.detail_folder):
            if filename.endswith("_job_detail.json"):
                filepath = os.path.join(self.detail_folder, filename)
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        detail_data = json.load(f)
                    admin_div = detail_data.get("administrative_division", "")
                    full_content = detail_data.get("full_content", "")
                    job_title = detail_data.get("job_title", "unknown_job").replace("/", "_").replace(":", "_").replace("*", "_")
                    # 判断是否包含事业编关键词
                    shiyebian_keywords = ["事业编","公务员"]
                    if any(keyword in admin_div for keyword in shiyebian_keywords) or any(keyword in full_content for keyword in shiyebian_keywords):
                        # 复制文件到hust_job_details_shiyebian文件夹
                        new_filename = f"{job_title}_job_detail.json"
                        new_filepath = os.path.join(self.detail_folder_shiyebian, new_filename)
                        with open(new_filepath, "w", encoding="utf-8") as nf:
                            json.dump(detail_data, nf, ensure_ascii=False, indent=2)
                        print(f"已复制至事业编文件夹：{new_filepath}")
                except Exception as e:
                    print(f"处理文件失败（{filepath}）：{str(e)}")

    def process_job_detail_guoqi(self):
        """
        对于job_details文件夹中的所有JSON文件，进行批量处理，
        首先判断'administrative_division'里面是否包含 国企，如果包含，将该文件复制到hust_job_details_guoqi文件夹中，文件名设置为 '{job_title}_job_detail.json'，
        如果不包含，判断full_content里面是否包含 国企，如果包含，将该文件复制到hust_job_details_guoqi文件夹中，文件名设置为 '{job_title}_job_detail.json'，
        """
        for filename in os.listdir(self.detail_folder):
            if filename.endswith("_job_detail.json"):
                filepath = os.path.join(self.detail_folder, filename)
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        detail_data = json.load(f)
                    admin_div = detail_data.get("administrative_division", "")
                    full_content = detail_data.get("full_content", "")
                    job_title = detail_data.get("job_title", "unknown_job").replace("/", "_").replace(":", "_").replace("*", "_")
                    # 判断是否包含事业编关键词
                    shiyebian_keywords = ["国企","央企","国有企业","国有","国有控股","国有资本","国有独资","国有参股","国有资产","国有资产监督管理委员会"]
                    if any(keyword in admin_div for keyword in shiyebian_keywords) or any(keyword in full_content for keyword in shiyebian_keywords):
                        # 复制文件到hust_job_details_guoqi文件夹
                        new_filename = f"{job_title}_job_detail.json"
                        new_filepath = os.path.join(self.detail_folder_guoqi, new_filename)
                        with open(new_filepath, "w", encoding="utf-8") as nf:
                            json.dump(detail_data, nf, ensure_ascii=False, indent=2)
                        print(f"已复制至国企文件夹：{new_filepath}")
                except Exception as e:
                    print(f"处理文件失败（{filepath}）：{str(e)}")

    def process_job_detail_wuhan_guoqi(self):
        """
        对于job_details文件夹中的所有JSON文件，进行批量处理，
        必须限制有武汉关键词才处理
        首先判断'administrative_division'里面是否包含 国企，如果包含，将该文件复制到hust_job_details_guoqi文件夹中，文件名设置为 '{job_title}_job_detail.json'，
        如果不包含，判断full_content里面是否包含 国企，如果包含，将该文件复制到hust_job_details_guoqi文件夹中，文件名设置为 '{job_title}_job_detail.json'，
        """
        for filename in os.listdir(self.detail_folder):
            if filename.endswith("_job_detail.json"):
                filepath = os.path.join(self.detail_folder, filename)
                try:
                    with open(filepath, "r", encoding="utf-8") as f:
                        detail_data = json.load(f)
                    admin_div = detail_data.get("administrative_division", "")
                    full_content = detail_data.get("full_content", "")
                    job_title = detail_data.get("job_title", "unknown_job").replace("/", "_").replace(":", "_").replace("*", "_")
                    # 判断是否包含事业编关键词
                    shiyebian_keywords = ["国企","央企","国有企业","国有","国有控股","国有资本","国有独资","国有参股","国有资产","国有资产监督管理委员会"]
                    wuhan_keywords = ["江岸区", "江汉区", "硚口区", "汉阳区", "武昌区", "青山区", "洪山区", "蔡甸区", "江夏区", "黄陂区", "新洲区", "东西湖区", "汉南区", "武汉"]
                    if (any(keyword in admin_div for keyword in shiyebian_keywords) or any(keyword in full_content for keyword in shiyebian_keywords)) and (any(keyword in admin_div for keyword in wuhan_keywords) or any(keyword in full_content for keyword in wuhan_keywords)):
                        # 复制文件到hust_job_details_wuhan_guoqi文件夹
                        new_filename = f"{job_title}_job_detail.json"
                        new_filepath = os.path.join(self.detail_folder_wuhan_guoqi, new_filename)
                        with open(new_filepath, "w", encoding="utf-8") as nf:
                            json.dump(detail_data, nf, ensure_ascii=False, indent=2)
                        print(f"已复制至武汉国企文件夹：{new_filepath}")
                except Exception as e:
                    print(f"处理文件失败（{filepath}）：{str(e)}")
    
    
        


if __name__ == "__main__":
    # 初始化爬虫实例
    job_scraper = HustJobInfo()
    # 一键爬取列表+详情（可传入自定义列表页URL，如爬取其他分页）
    # 示例：爬取第2页列表：job_scraper.crawl_all("https://job.hust.edu.cn/searchJob_2.jspx?fbsj=&q=&type=2")
    # job_scraper.crawl_all(pages=50)
    job_scraper.process_job_detail()
    job_scraper.process_job_detail_shiyebian()
    job_scraper.process_job_detail_guoqi()
    job_scraper.process_job_detail_wuhan_guoqi()