"""空き家バンクの一覧から物件の詳細ページを全部たどって集める（Actions）。
引数: 下の SITES の名（カンマ区切り）。出力 data/raw/banks/{名}.json  {"list": [...], "details": [...]}"""
from __future__ import annotations
import json, re, sys, time, urllib.parse
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from collect_seeds import page  # noqa: E402

OUT = Path(__file__).resolve().parent.parent / "data" / "raw" / "banks"
V = lambda host: ([f"https://{host}/bank/"], r"/bank/page/\d+/?$", r"/bank/(?!page/)[^/?#]+/?$")
SITES = {
    # 岡山
    "misaki": V("misaki-akiyabank.com"), "takahashi": V("takahashi-akiyabank.com"),
    "yakage": (["https://www.town.yakage.okayama.jp/ijyu/vacant-house/house.html"], r"house\d*\.html$|page=\d+", r"/vacant-house/\d+\.html$"),
    "kumenan": (["https://www.town.kumenan.lg.jp/iju/property/property_list.html"], r"property_list.*\.html$", r"/iju/property/\d+\.html$"),
    "ibara": (["https://ibaragurashi.jp/cgi-bin/mt/mt-cdsearch.cgi?search=%25&IncludeBlogs=12&blog_id=12"], r"mt-cdsearch\.cgi.*(page|offset|limit)", r"/house-detail/akiya/[^/]+\.html$"),
    "akaiwa": (["https://www.city.akaiwa.lg.jp/iju/sumu/akiya/bukken.html"], r"bukken\d*\.html$", r"sumai-okayama|/bukken/|detail"),
    # 奈良
    "naracity": V("naracity-akiyabank.com"), "uda": V("udacity-akiyabank.com"), "sakurai": V("sakuraicity-akiyabank.com"),
    "gojo": V("gojocity-akiyabank.com"), "gose": V("gosecity-akiyabank.com"), "shimoichi": V("shimoichi-akiyabank.com"),
    "tenkawa": V("tenkawa-akiyabank.com"), "yamazoe": V("yamazoe-akiyabank.com"), "katsuragi": V("katsuragi-akiyabank.com"),
    "yamatokoriyama": V("yamatokoriyama-akiyabank.com"),
    # 大阪（大阪版・空家バンクの市町村ページ → 空家詳細情報）
    "osaka": ([f"http://bank.osaka-sumai-refo.com/akiya/{m}/" for m in "chihayaakasaka fujiidera habikino hannan ibaraki ikeda izumi izumiotsu izumisano kaizuka kanan kashiwara kawachinagano kumatori misaki moriguchi neyagawa nose osakasayama sennan suita taishi takaishi takatsuki tondabayashi toyonaka toyono yao".split()],
              r"/akiya/[a-z]+/?(\?|page|$)", r"\.pdf$|/akiya/[a-z]+/\d+|detail"),
    # 千葉
    "kamogawa": (["https://www.city.kamogawa.lg.jp/site/iju/list34.html"], r"/site/iju/list34(-\d+)?\.html$", r"/site/iju/\d+\.html$"),
    "otaki": (["https://www.town.otaki.chiba.jp/kanko_iju_bunka/kanko_iju/ijyu/2/1146.html", "https://www.town.otaki.chiba.jp/kanko_iju_bunka/kanko_iju/ijyu/2/index.html"], r"/ijyu/2/(index|\d+)\.html$", r"\.pdf$|/ijyu/2/\d+\.html$"),
    "chonan": (["https://www.town.chonan.chiba.jp/kurashi/jutaku/akiya/"], r"/akiya/(page/\d+/)?$|/akiya/[^/]+/$", r"wp-content/uploads/.*\.pdf$"),
    "mutsuzawa": (["https://www.town.mutsuzawa.chiba.jp/akiya"], r"/akiya/?(page/\d+/?)?$", r"/akiya/no-[^/]+/?$"),
    "minamiboso": (["https://www.minamibosocity-iju.jp/guide/house/vacant/"], r"/vacant/(page/\d+/)?(\?.*)?$", r"/vacant/[^/]+/?$|/house/[^/]+/\d+"),
    "isumi": (["https://uji-isumi.com/project"], r"/project(/page/\d+)?/?$|project-cat/(?!contracted)", r"/project/[^/]+/?$"),
    # 群馬（県の空き家関連情報ページ https://www.pref.gunma.jp/page/5689.html から）
    "nanmoku": (["https://nanmoku.org/blog/category/house-bank/release/"], r"/house-bank/release/page/\d+/?$", r"/blog/\d{4}/\d\d/\d\d/(housebank[^/]*|%e3%80%90no-\d+[^/]*|\d+)/?$"),
    "katashina": (["https://katashina-iju.jp/akiya-bank/"], r"/akiya-bank/(page/\d+/)?$", r"katashina-iju\.jp/akiya/[^/]+/?$"),
    "g_takayama": (["https://www.vill.takayama.gunma.jp/02chiiki/iju-teiju/akiya-bank/bukken.html"], r"/akiya-bank/bukken[^/]*\.html$", r"\.pdf$|/akiya-bank/bukken/.+\.html$"),
    "kanna": (["https://www.town.kanna.gunma.jp/soshiki/somuka_gikaijimukyoku/4/49.html"], r"^$", r"/somuka_gikaijimukyoku/4/\d+\.html$"),
    "kanra": (["https://www.town.kanra.lg.jp/kikaku/chousei/akiya/20200331163723.html"], r"^$", r"\.pdf$|/chousei/akiya/\d+\.html$"),
    "g_midori": (["https://www.city.midori.gunma.jp/kankyo/1001623/1001722/1005000/index.html"], r"/1005000/index\.html$", r"/1005000/\d+\.html$|\.pdf$"),
    "maebashi": (["https://www.city.maebashi.gunma.jp/soshiki/toshikeikakubu/kenchikujutaku/gyomu/2/1/31159.html"], r"^$", r"/material/files/group/63/R\d.*\.pdf$"),
    "shibukawa": (["https://www.city.shibukawa.lg.jp/kurashi/000048/000052/p005590.html"], r"^$", r"/manage/contents/upload/.*\.pdf$"),
    "g_ota": (["https://www.city.ota.gunma.jp/page/1150.html"], r"^$", r"/uploaded/attachment/\d+\.pdf$"),
    "nakanojo": (["https://www.town.nakanojo.gunma.jp/site/ijyu/1382.html"], r"^$", r"/uploaded/attachment/\d+\.pdf$"),
    "tatebayashi": (["https://www.city.tatebayashi.gunma.jp/sp008/060/050/20201120175324.html"], r"^$", r"\.pdf$"),
    # 岐阜（県住宅課 https://www.pref.gifu.lg.jp/page/3584.html の市町村リンクから）
    "gf_nakatsugawa": (["https://www.nakatugawa.com/akiyanews"], r"akiyanews(/page/\d+)?/?$|akiyanews/?\?.*page", r"/akiya/(sellhouse|leasehouse)/\d+\.html$"),
    "gf_ena": (["https://kurashi.enalifebizsupport.jp/akiyabank/"], r"/akiyabank/(page/\d+/)?$", r"/akiyabank/\d+/?$"),
    # 兵庫（県のページの資料PDFから市町村の窓口・空き家バンクを拾う）
    "hyogo_docs": (["https://web.pref.hyogo.lg.jp/ks26/machi-saisei/seido-ichiran.html", "https://web.pref.hyogo.lg.jp/ks26/machi-saisei/sato-akiya/sato-akiya.html"], r"^$", r"(ijuukigyounoshiori_r8|r8shityoutanntoumadoguti)\.pdf$"),
    "hg_sasayama": (["https://classo.jp/housesearch/"], r"/housesearch/?(\?.*|page/\d+/?)?$", r"/house/g\d+[a-z]?/?$"),
    "hg_toyooka": (["https://tonderu-local.com/sumai/"], r"/sumai/(page/\d+/)?$", r"/sumai/fudo/\d+/?$"),
    "hg_shiso": (["https://www.city.shiso.lg.jp/cgi-bin/recruit.php/2/list"], r"recruit\.php/\d+/list", r"recruit\.php/\d+/detail/\d+"),
    "hg_asago": (["https://www.asago-akiyabank.jp/house/", "https://www.asago-akiyabank.jp/"], r"/house/(page/\d+/)?$", r"/house/\d+/$"),
    "hg_yabu": (["https://www.yabuakiyabank.jp/category/house/"], r"/category/house/(page/\d+/)?$", r"yabuakiyabank\.jp/\d+/?$"),
    "hg_kami": (["https://kamicho-ijyu.com/house/"], r"/house/(page/\d+/)?$", r"kamicho-ijyu\.com/house/(?!page)[^/]+/?$"),
    "hg_shinonsen": (["https://ijyu.shinonsen.com/akiya/"], r"/akiya/(page/\d+/)?$", r"/akiya/a-[^/]+/?$"),
    "hg_taka": (["https://teiju.takacho.net/live/"], r"/live/(page/\d+/)?$", r"/live/(?!page)[^/]+/?$"),
    # 鳥取（県の定住機構ページ furusato.tori-info.co.jp/iju/estate/akiyabank/ の市町バンク一覧から）
    "tt_yazu": (["https://www.yyp.or.jp/iju/bukkenjohou/"], r"/bukkenjohou/(page/\d+/)?$", r"yyp\.or\.jp/bukken\d+/?$"),
    "tt_yonago": (["https://www.city.yonago.lg.jp/25530.htm"], r"^$", r"city\.yonago\.lg\.jp/\d+\.htm$|\.pdf$"),
    "tt_kurayoshi": (["https://www.city.kurayoshi.lg.jp/4975.htm", "https://www.city.kurayoshi.lg.jp/4977.htm"], r"^$", r"kurayoshi\.lg\.jp/item/\d+\.htm$"),
    "tt_hokuei": (["https://www.e-hokuei.net/soshiki/9/1749.html"], r"^$", r"/soshiki/9/\d+\.html$|\.pdf$"),
    "tt_chizu": (["https://www1.town.chizu.tottori.jp/chizu/town/emigration/live/1/m140/"], r"^$", r"\.pdf$"),
    "tt_tottori": (["https://www.city.tottori.lg.jp/page/5828.html"], r"^$", r"\.pdf$|/page/\d+\.html$"),
    "tt_iwami": (["https://www.iwami.gr.jp/dd.aspx?menuid=2134"], r"^$", r"shousai.*\.pdf$"),
    "tt_hino": (["https://www.town.hino.tottori.jp/2467.htm"], r"^$", r"/secure/\d+/.*\.pdf$"),
    "tt_kofu": (["https://www.koufunotayori.jp/category/ijuu/akiyabank/"], r"/akiyabank/page/\d+/?$", r"koufunotayori\.jp/(?!category|tag|page)[^/]+/?$"),
    "tt_wakasa": (["https://www.town.wakasa.tottori.jp/ijuteiju_akiya_joho_site/sumai/932.html"], r"^$", r"/sumai/\d+\.html$|\.pdf$"),
    # 島根（ふるさと島根定住財団「くらしまねっと」の空き家一覧。市町村の空き家バンク物件を載せている）
    "sm_kurashima": (["https://www.kurashimanet.jp/home/vacant"], r"/home/vacant(/search)?\?.*page=\d+", r"/home/vacant/(detail/)?\d+/?$"),
    # 神奈川（12/19 もう一度：西部と県西）
    "kn_hadano": (["https://www.tanzawalife.net/vacanthousedatabase.html"], r"vacanthousedatabase.*\.html$", r"tanzawalife\.net/(?!vacanthousedatabase\.html).*\.(html|pdf)$"),
    "kn_aikawa": (["https://www.town.aikawa.kanagawa.jp/kurashi/juutaku/akiya/7008.html"], r"^$", r"/material/files/group/15/.*\.pdf$"),
    "kn_sagamihara": (["https://www.city.sagamihara.kanagawa.jp/kurashi/1026489/sumai/1026511/1016822.html"], r"^$", r"/001/016/822/2026/03\.pdf$|akiya.*\.pdf$"),
    "kn_iesagami": (["https://ie-sagami.jp/search_odawara/", "https://ie-sagami.jp/search_minamiashigara/", "https://ie-sagami.jp/search_manazuru/", "https://ie-sagami.jp/search_yugawara/"], r"/search_\w+/(page/\d+/)?(\?.*)?$", r"ie-sagami\.jp/(?!search_|info/|category/)[\w-]+/[\w%-]+/?$"),
    "kn_hakone": (["https://www.hakonetown-akiyabank.com/house"], r"^$", r"hakonetown-akiyabank\.com/(post|house)/[^/]+$"),
    # 新潟（県の「にいがた暮らし」空き家情報検索。県ページ pref.niigata.lg.jp/sec/toshiseisaku/akiya-bank.html に30市町村のバンク一覧）
    "ng_kurashi": (["https://niigatakurashi.com/akiya-search/"], r"/akiya-search/?(page/\d+/?)?(\?.*)?$", r"niigatakurashi\.com/akiya(-search)?/(?!page)[\w%-]+/?$"),
    "ng_aga": (["https://www.town.aga.niigata.jp/cgi-bin/recruit.php/2/list"], r"recruit\.php/\d+/list", r"recruit\.php/\d+/detail/\d+"),
    "ng_aga2": (["https://niigatakurashi.com/akiya/123776/", "https://niigatakurashi.com/akiya/123875/", "https://niigatakurashi.com/akiya/124072/", "https://niigatakurashi.com/akiya/123679/"] + [f"https://www.town.aga.niigata.jp/cgi-bin/recruit.php/2/list{x}" for x in ("?page=2", "?page=3", "/2", "/3", "?p=2", "?p=3", "?pg=2", "?pg=3")], r"^$", r"town\.aga\.niigata\.jp/cgi-bin/recruit\.php/\d+/detail/\d+"),
    "ng_mitsuke": (["https://sumai-mitsuke.com/house/", "https://sumai-mitsuke.com/house/s70/", "https://sumai-mitsuke.com/"], r"sumai-mitsuke\.com/(house|akiya)/?(page/\d+/?)?$", r"(?i)sumai-mitsuke\.com/house/[^/]*s-?70/?$"),
    "ng_ojiya": (["https://www.city.ojiya.niigata.jp/site/iju/akiyabank.html"], r"/site/iju/akiyabank[\w-]*\.html$", r"\.pdf$"),
    "ng_mitsuke2": (["https://sumai-mitsuke.com/houselist/"], r"sumai-mitsuke\.com/houselist/?(page/\d+/?)?(\?.*)?$", r"(?i)sumai-mitsuke\.com/(house/[^/]*s-?70/?|wp-content/uploads/.*\.(pdf|jpe?g|png))$"),
    # 富山・石川（12/20）
    "tm_seed": (["https://www.pref.toyama.jp/documents/21015/20240901support.pdf", "https://www.chisou.go.jp/iikamo/search/area16.html"], r"^$", r"^$"),
    "is_komatsu": (["https://www.city.komatsu.lg.jp/material/files/group/21/AkiyaBank20260514.pdf"], r"^$", r"^$"),
    "is_navi": (["https://iju.ishikawa.jp/akiya/buy_all.php", "https://iju.ishikawa.jp/akiya/rent_all.php"], r"/akiya/(buy|rent)_all\.php(\?.*)?$", r"/akiya/ak_detail\.php\?ak_id=\d+"),
    "is_nanao": (["https://nanaogurashi.jp/bank-vacant-house/"], r"/bank-vacant-house/?(page/\d+/?)?(\?.*)?$", r"nanaogurashi\.jp/(bank-vacant-house|vacant-house|house|bukken)/[^/?#]+/?$"),
    "is_wajima": (["https://akiyadb.wajimanavi.jp/"], r"akiyadb\.wajimanavi\.jp/(\?.*|page/\d+/?|list.*)?$", r"akiyadb\.wajimanavi\.jp/(?!page)[^?#]*\d+[^?#]*$"),
    "is_kaga": (["https://www.city.kaga.ishikawa.jp/kurashi/sumai/akiya/index.html"], r"/kurashi/sumai/akiya/(index|\d+)\.html$", r"\.pdf$|/kurashi/sumai/akiya/\d+\.html$"),
    "is_hakui": (["https://www.city.hakui.lg.jp/iju/house/akiya/index.html"], r"/iju/house/akiya/(index|\d+)\.html$", r"\.pdf$|/iju/house/akiya/\d+\.html$"),
    "is_anamizu": (["https://www.town.anamizu.lg.jp/akiyabank/"], r"/akiyabank/?(page/\d+/?)?(\?.*)?$", r"/akiyabank/(?!page)[^/?#]+/?$|\.pdf$"),
    "fk_cards": ([f"https://akiya.pref.fukui.lg.jp/webroot/public/estate/detail/{i}" for i in (6, 7, 23, 24, 25, 76, 77, 79, 87, 88, 92)], r"^$", r"storage/item/\d+/(certificate|registration-card)/[^?#]*\.pdf$"),
    "sg_takashima": (["https://move-takashima.jp/sumai", "https://move-takashima.jp/house/"], r"move-takashima\.jp/(sumai|house)/?(page/\d+/?)?(\?.*)?$", r"move-takashima\.jp/house/\d+/?$"),
    "sg_maibara": (["https://koisuru-akiya.com/"], r"koisuru-akiya\.com/((category|tag)/[^?#]*|page/\d+/?)?$", r"koisuru-akiya\.com/\d{4}/\d{2}/\d{2}/[a-z]+-\d+/?$"),
    "sg_hino": (["https://www.town.shiga-hino.lg.jp/0000002170.html"], r"0000002170\.html$", r"shiga-hino\.lg\.jp/.*\.pdf$"),
    "sg_nagahama": (["https://nakanaka-nagahama.lg.jp/housing/akiya/"], r"nakanaka-nagahama\.lg\.jp/housing/akiya/?(page/\d+/?)?(\?.*)?$", r"nakanaka-nagahama\.lg\.jp/housing/akiya/[^?#]+/?$"),
    "sg_hikone": (["https://www.hikone-akiya.com/sale", "https://www.hikone-akiya.com/rent"], r"hikone-akiya\.com/(sale|rent)/?$", r"hikone-akiya\.com/(sale|rent)/[A-Za-z]+\d+/?$"),
    "tm_himi": (["https://himi-akiya.net/property/"], r"himi-akiya\.net/property/(page/\d+/?)?(\?.*)?$", r"himi-akiya\.net/property/\d+/?$"),
    "tm_nanto": (["https://kurashi.city.nanto.toyama.jp/akiya/akiyabank/", "http://www.kurashi.city.nanto.toyama.jp/akiya/akiyabank/"], r"/akiya/akiyabank/?(page/\d+/?)?(\?.*)?$", r"/akiya/(?!akiyabank/?$)[^?#]*\d+[^?#]*$"),
    "tm_takaoka": (["https://www.city.takaoka.toyama.jp/cgi-bin/recruit.php/1/list?page_no=5270"], r"recruit\.php/\d+/list", r"recruit\.php/\d+/detail/\d+"),
    "tm_imizu": (["https://www.city.imizu.toyama.jp/iju/akiya/akiyaList.aspx"], r"akiyaList\.aspx", r"akiya(Detail|Dtl)[^/]*\.aspx\?|\.pdf$"),
    "tm_tonami": (["https://www.tonami-life.net/archives/category/news/akiya"], r"/category/news/akiya(/page/\d+)?/?$", r"tonami-life\.net/archives/\d+/?$"),
    "tm_oyabe": (["https://www.city.oyabe.toyama.jp/ijyu/1001572/1003141/index.html"], r"/1003141/(index|\d+)\.html$", r"\.pdf$|/1003141/\d+\.html$"),
    "tm_takaoka2": (["https://www.city.takaoka.toyama.jp/cgi-bin/recruit.php/1/list?page_no=5270"], r"recruit\.php/1/list\?", r"/material/recruit/1/\d+/\d+\.pdf$"),
    "tm_tonami2": (["https://www.tonami-life.net/archives/tag/akiya-akichi-bank"], r"/tag/akiya-akichi-bank(/page/\d+)?/?$", r"tonami-life\.net/archives/\d+/?$"),
    "tm_nanto2": (["http://kurashi.city.nanto.toyama.jp/house/"], r"/house/?(page/\d+/?)?(\?.*)?$", r"kurashi\.city\.nanto\.toyama\.jp/house/(?!page)[^?#]+$"),
    "tm_oyabe2": (["https://www.city.oyabe.toyama.jp/ijyu/1001572/1003141/1004072.html"], r"^$", r"\.pdf$|/1003141/\d+\.html$"),
    "tm_imizu2": (["https://imizu-ijyu.com/akiya-bank/"], r"/akiya-bank/?(page/\d+/?)?(\?.*)?$", r"imizu-ijyu\.com/(akiya-bank|akiya|bank)/(?!page)[^?#]+/?$"),
    "is_kaga2": (["https://www.city.kaga.ishikawa.jp/kurashi/sumai/akiya/3301.html"], r"^$", r"\.pdf$"),
    "ng_tsubame": (["https://www.city.tsubame.niigata.jp/cgi-bin/recruit.php/3/list"], r"recruit\.php/\d+/list", r"recruit\.php/\d+/detail/\d+"),
    "gf_ena_pdf": (["https://kurashi.enalifebizsupport.jp/akiyabank/24223/", "https://kurashi.enalifebizsupport.jp/akiyabank/882/", "https://kurashi.enalifebizsupport.jp/akiyabank/878/", "https://kurashi.enalifebizsupport.jp/akiyabank/859/"], r"^$", r"/wp-content/uploads/20\d\d/\d\d/[0-9a-f]{32}(-1)?\.pdf$"),
    "gf_hida": (["https://www.city.hida.gifu.jp/site/sumutokonet/list288.html", "https://www.city.hida.gifu.jp/site/sumutokonet/list289.html", "https://www.city.hida.gifu.jp/site/sumutokonet/list290.html"], r"/sumutokonet/list\d+(-\d+)?\.html$", r"/sumutokonet/\d+\.html$"),
    "gf_takayama": (["https://www.city.takayama.lg.jp/shisei/1015214/1015625/1018203/1018223/index.html"], r"/1018223/index(_\d+)?\.html$", r"/1018223/\d+\.html$|\.pdf$"),
    "gf_gero": (["https://www.city.gero.lg.jp/akiya/"], r"/akiya/(\?.*|index.*|list.*|page.*)$", r"/akiya/(detail|show|view|\d+)"),
    "gf_ibigawa": (["https://www.town.ibigawa.lg.jp/page/1667.html"], r"^$", r"/uploaded/attachment/\d+\.pdf$"),
    "gf_sekigahara": (["https://www.town.sekigahara.gifu.jp/4566.htm"], r"^$", r"/secure/5855/h\d+\.pdf$"),
    "gf_kawabe": (["https://www.kawabe-gifu.jp/?page_id=16351"], r"^$", r"\?akiya="),
    "gf_minokamo": (["http://minokamojikan.jp/live/", "https://minokamojikan.jp/live/"], r"/live/(page/\d+/)?$", r"/akiya_info/"),
    # 三重・和歌山（県の移住サイトの一覧だけ。一覧に築年・こだわり条件が出る）
    "yg_abu": ([f"https://www.town.abu.lg.jp/akiyabank/page/{i}/" for i in range(1, 6)], r"^$", r"abu\.lg\.jp/house/\d+/?$"),
    "yg_oshima": (["https://teiju-suo-oshima.com/akiya"] + [f"https://teiju-suo-oshima.com/akiya/page/{i}" for i in range(2, 8)], r"^$", r"teiju-suo-oshima\.com/akiya/(?!page)[^/]+/?$"),
    "yg_iwakuni": (["https://iwakuni-iju.jp/akiyajoho"], r"akiyajoho/page/\d+/?$", r"iwakuni-iju\.jp/fudo/"),
    "yg_mine": (["https://sundemine.jp/akiya/"], r"sundemine\.jp/akiya/page/\d+/?$", r"sundemine\.jp/akiya/\d+/?$"),
    "yg_yamaguchi": (["https://www.sumusumuyamaguchi.jp/bukkentypes/salehouse/", "https://www.sumusumuyamaguchi.jp/bukkentypes/renthouse/"], r"bukkentypes/\w+/page/\d+/?$", r"sumusumuyamaguchi\.jp/akiyasbank/[^/]+/?$"),
    "yg_shimo": (["https://akiya.shimonoseki-life.jp/"], r"shimonoseki-life\.jp/page/\d+/?$", r"shimonoseki-life\.jp/\d+/?$"),
    "yg_ube": (["https://ube-iju.jp/house_list/"], r"house_list/page/\d+/?$", r"ube-iju\.jp/house/\d+/?$"),
    "yg_nagato": (["https://www.nagatoteiju.com/akiya?sort=YEAR_ASC&exclude_deals"], r"nagatoteiju\.com/akiya/page/2\?sort=YEAR_ASC", r"nagatoteiju\.com/akiya/\d+(%e3%80%80)?/?$"),
    "tk_mima": (["https://mima-akiyabank.com/bank/"], r"mima-akiyabank\.com/bank/page/\d+/?$", r"mima-akiyabank\.com/bank/\d+/?$"),
    "tk_kaiyo": (["https://www.town.kaiyo.lg.jp/docs/2016040400050/"], r"^$", r"kaiyo\.lg\.jp/docs/20(1[6-9]|2\d)\d{9}/$"),
    "kc_iju": (["https://kochi-iju.jp/house/"] + [f"https://kochi-iju.jp/house/?mylist={i}" for i in range(9, 700, 8)], r"^$", r"kochi-iju\.jp/house/details_\d+\.html$"),
    "eh_ozu": (["https://www.city.ozu.ehime.jp/site/iju-teiju/", "https://www.city.ozu.ehime.jp/site/iju-teiju/sumai.html", "https://www.city.ozu.ehime.jp/akiyabank/"], r"ozu\.ehime\.jp/(akiyabank/(index|list)[\w-]*\.html|site/iju-teiju/(list|sumai)[\w-]*\.html)$", r"ozu\.ehime\.jp/akiyabank/1-1-\d+\.html$"),
    "eh_uchiko": (["https://www.town.uchiko.ehime.jp/teijyu-akiya/search/search.php"], r"teijyu-akiya/search/search\.php\?.*page", r"uchiko\.ehime\.jp/teijyu-akiya/(?!search)[\w/-]+\.html$"),
    "eh_kuma": (["https://www.kumakogen.jp/site/iju/list98-409.html", "https://www.kumakogen.jp/site/iju/6892.html"], r"kumakogen\.jp/site/iju/list98-409(-\d+)?\.html$", r"kumakogen\.jp/site/iju/\d{4,5}\.html$"),
    "eh_ikata": (["https://www.town.ikata.ehime.jp/akiya/search/search.php", "https://www.town.ikata.ehime.jp/site/iju-teiju/"], r"ikata\.ehime\.jp/akiya/search/search\.php\?.*page", r"ikata\.ehime\.jp/akiya/iju-teiju/\d+\.html$"),
    "eh_toon": (["https://toon-iju.com/akiya/"], r"toon-iju\.com/akiya/(page/\d+/?|\?.*page.*)$", r"toon-iju\.com/akiya/\d+\.html$"),
    "eh_imabari": (["https://iju-imabari.jp/category/akiya-bank/baibai-bukken/", "https://iju-imabari.jp/category/akiya-bank/chintai-bukken/"], r"iju-imabari\.jp/category/akiya-bank/\w+-bukken/page/\d+/?$", r"iju-imabari\.jp/(?!category|vacant-house)[\w-]+/\d+/?$|iju-imabari\.jp/akiya-bank/[\w-]+/?$"),
    "eh_matsuno": (["https://www.town.matsuno.ehime.jp/site/akiya/6960.html", "https://www.town.matsuno.ehime.jp/site/akiya/"], r"matsuno\.ehime\.jp/site/akiya/index-\d+\.html$", r"matsuno\.ehime\.jp/site/akiya/\d{4,5}\.html$"),
    "eh_iyo": (["https://akisapo-iyo.com/akiya_list"], r"akisapo-iyo\.com/akiya_list/?(page/\d+/?)?$", r"akisapo-iyo\.com/(index\.php/)?\d{4,6}/?$"),
    "fk_ukiha": (["https://www.city.ukiha.fukuoka.jp/list00264.html"], r"ukiha\.fukuoka\.jp/list00264(_\d+)?\.html$", r"ukiha\.fukuoka\.jp/kiji\d+/index\.html$"),
    "fk_asakura": (["https://www.city.asakura.lg.jp/akiya/"], r"asakura\.lg\.jp/akiya/(list|index)[\w-]*\.html$", r"asakura\.lg\.jp/(akiya|site/akiya)/\d+\.html$|asakura\.lg\.jp/akiya/[\w-]+/\d+\.html$"),
    "fk_soeda": (["https://www.town.soeda.fukuoka.jp/site/soeda-life/"], r"soeda\.fukuoka\.jp/site/soeda-life/list[\w-]*\.html$", r"soeda\.fukuoka\.jp/site/soeda-life/\d+\.html$"),
    "fk_buzen": (["https://www.city.buzen.lg.jp/akiya/akiyabank_search_forsale.html", "https://www.city.buzen.lg.jp/akiya/akiyabank_search_forrent.html"], r"^$", r"buzen\.lg\.jp/akiya/(?!akiyabank_)[\w/-]*\d+[\w-]*\.html$|buzen\.lg\.jp/akiya/.*\.pdf$"),
    "fk_yame": (["https://yame.travel/ijyu/vacants"], r"yame\.travel/ijyu/vacants(/page/\d+|\?page=\d+)/?$", r"yame\.travel/ijyu/vacants/[\w-]+/?$"),
    "sg_kashima": (["https://www.city.saga-kashima.lg.jp/main/33007.html"], r"^$", r"saga-kashima\.lg\.jp/main/\d{5}\.html$"),
    "sg_ureshino": (["https://www.city.ureshino.lg.jp/kurashi/teiju/akiya/_20368.html"], r"ureshino\.lg\.jp/kurashi/teiju/akiya/_20368/_\d+\.html$", r"ureshino\.lg\.jp/kurashi/teiju/akiya/_20368/_\d+/_\d+\.html$"),
    "sg_tara": (["https://www.town.tara.lg.jp/kurashi/_3629/_1661/_1987.html"], r"^$", r"tara\.lg\.jp/kurashi/_3629/_1661/_1987/_\d+\.html$|tara\.lg\.jp/.*\.pdf$"),
    "sg_ogi": (["https://www.city.ogi.lg.jp/main/20852.html"], r"^$", r"ogi\.lg\.jp/main/\d+\.html$|ogi\.lg\.jp/.*\.pdf$"),
    "ng_goto": (["https://goto.nagasaki-tabinet.com/iju/vacant-house/index.html", "https://goto.nagasaki-tabinet.com/iju/vacant-house/index_2_4___0_.html"], r"^$", r"goto\.nagasaki-tabinet\.com/iju/vacant-house/detail_\d+\.html$"),
    "ng_iki": (["https://ikishimagurashi.jp/step/houselist"], r"houselist(/page/\d+|\?.*page=\d+)/?$", r"ikishimagurashi\.jp/(step/)?house(list)?/[\w-]+/?$"),
    # 大分・宮崎（12/28）
    "oi_kunisaki": ([f"https://www.city.kunisaki.oita.jp/site/akiyabank/list152-{i}.html" for i in (442, 443, 444, 445)], r"^$", r"kunisaki\.oita\.jp/akiyabank/akiyabank/\d+\.html$"),
    "oi_kitsuki": (["https://www.city.kitsuki.lg.jp/cgi-bin/recruit.php/1/list"] + [f"https://www.city.kitsuki.lg.jp/cgi-bin/recruit.php/1/list{x}" for x in ("?page_no=2", "?page_no=3", "?page_no=4", "?page=2", "?page=3", "?page=4", "?p=2", "?p=3", "?p=4")], r"^$", r"recruit\.php/\d+/detail/\d+"),
    "oi_usuki": (["https://www.city.usuki.oita.jp/docs/2020030500033/"], r"^$", r"usuki\.oita\.jp/docs/2020030500033/file_contents/[^/]+\.pdf$"),
    "mz_kijo": (["https://www.town.kijo.lg.jp/sosikikarasagasu/tiikiseisakuka/3/1/290.html"], r"^$", r"kijo\.lg\.jp/sosikikarasagasu/tiikiseisakuka/3/1/(?!290)\d+\.html$"),
    "mz_kunitomi": (["http://sousei.town.kunitomi.miyazaki.jp/houselist/"], r"kunitomi\.miyazaki\.jp/houselist/(page/\d+/?|index_\d+\.html)$", r"kunitomi\.miyazaki\.jp/houselist/\d{4}/\d\d/\d\d/house_\d+\.html$"),
    "mz_nishimera": (["https://nishimera-life.jp/vacant/"], r"nishimera-life\.jp/vacant/page/\d+/?$", r"nishimera-life\.jp/vacant/(?!page)[^/#?]+/?$"),
    "mz_kawaminami": (["https://life-kawaminami.jp/house_category/buy/", "https://life-kawaminami.jp/house_category/lease/"], r"house_category/(buy|lease)/page/\d+/?$", r"life-kawaminami\.jp/house/%[^/#?]+/?$"),
    "mz_kobayashi": (["https://tenandoproject.com/akiyabank_list"], r"akiyabank_list/page/\d+/?$", r"tenandoproject\.com/akiya_bank/[^/#?]+/?$"),
    "mz_gokase": (["https://www.town.gokase.miyazaki.jp/promo/sumu/sumainojouhou/akiyajouhoubank/tourokubukken/index.html"], r"tourokubukken/index_?\d*\.html$", r"tourokubukken/(?!index)[\w-]+\.html$|\.pdf$"),
    # 鹿児島・栃木（12/29）
    "kg_izumi": (["https://www.city.kagoshima-izumi.lg.jp/page/page_00815.html"], r"^$", r"kagoshima-izumi\.lg\.jp/page/page_0(12699|11105|11104|7209|12304)\.html$"),
    "kg_mosumi": (["https://www.town.minamiosumi.lg.jp/kikaku/kurashi/sumai/akiya/akiya.html"], r"^$", r"minamiosumi\.lg\.jp/kikaku/kurashi/sumai/akiya/documents/akiya(281|277|260|235|212|207|187|165|160|135)\.pdf$"),
    "tg_nakagawa": (["https://shigen.town.tochigi-nakagawa.lg.jp/archives/property"], r"archives/property/page/\d+/?$", r"tochigi-nakagawa\.lg\.jp/archives/property/\d+/?$"),
    "tg_sano": (["https://www.city.sano.lg.jp/cgi-bin/recruit.php/2/list"], r"recruit\.php/2/list\?page_no=\d+$", r"recruit\.php/2/detail/\d+"),
    "tg_nikko": (["https://www.city.nikko.lg.jp/cgi-bin/recruit.php/3/list"], r"recruit\.php/3/list\?page_no=\d+$", r"recruit\.php/3/detail/\d+"),
    "tg_karasuyama": (["https://www.city.nasukarasuyama.lg.jp/teiju/akiya.php"], r"^$", r"nasukarasuyama\.lg\.jp/teiju/akiya\.php\?mode=detail&code=\d+$"),
    "tg_pref": (["https://tochigi-akiya.pref.tochigi.lg.jp/bank/search/"], r"tochigi-akiya\.pref\.tochigi\.lg\.jp/bank/search/\?.*page=\d+", r"tochigi-akiya\.pref\.tochigi\.lg\.jp/bank/detail/[0-9a-f-]{36}$"),
    "tg_pref_old": ([f"https://tochigi-akiya.pref.tochigi.lg.jp/bank/search/?sort_order=5&{k}={i}" for k in ("page", "p", "pg") for i in (1, 2, 3)], r"^$", r"tochigi-akiya\.pref\.tochigi\.lg\.jp/bank/detail/[0-9a-f-]{36}$"),
    "tg_nikko2": ([f"https://www.city.nikko.lg.jp/cgi-bin/recruit.php/3/list?page={i}" for i in (2, 3, 4)], r"^$", r"recruit\.php/3/detail/\d+"),
    "tg_sano2": ([f"https://www.city.sano.lg.jp/cgi-bin/recruit.php/2/list?page={i}" for i in (2, 3, 4)], r"^$", r"recruit\.php/2/detail/\d+"),
    "ib_pref": (["https://iju-ibaraki.jp/residence/"], r"iju-ibaraki\.jp/residence/page/\d+/?$", r"iju-ibaraki\.jp/residence/akiya/\d+\.html$"),
    "fk_bange": (["https://www.town.aizubange.fukushima.jp/site/akiya-bank/5382.html"] + [f"https://www.town.aizubange.fukushima.jp/site/akiya-bank/list10-4{i}.html" for i in range(1, 6)], r"akiya-bank/list10-4\d(-\d+)?\.html$", r"aizubange\.fukushima\.jp/site/akiya-bank/\d{5}\.html$"),
    "fk_iju": (["https://www.fukushima-iju.jp/vacant-house/index.html"], r"fukushima-iju\.jp/vacant-house/(index|list|search)[^/]*\.html(\?.*)?$|vacant-house/\?", r"fukushima-iju\.jp/vacant-house/(detail|house)[^ ]*$"),
    "ym_mogami": (["https://mogami.akiyanomori.jp/propertylist"], r"akiyanomori\.jp/propertylist(/page/\d+/?|\?.*)?$", r"mogami\.akiyanomori\.jp/archives/property/[^/?#]+/?$"),
    "ym_tsuruoka": (["https://t-landbank.org/?searchbutton=%E6%A4%9C%E3%80%80%E7%B4%A2&csp=search_add&feadvns_max_line_6=1&fe_form_no=6"], r"t-landbank\.org/(page/\d+/?)?\?.*searchbutton", r"t-landbank\.org/bukken/\d+/?$"),
    "ym_nishikawa": (["https://www.town.nishikawa.yamagata.jp/site/iju/list18-49.html"], r"site/iju/list18-49(-\d+)?\.html$", r"nishikawa\.yamagata\.jp/site/iju/\d{4,5}\.html$"),
    "ak_daisen": (["https://www.city.daisen.lg.jp/genre/machizukuri/akiyabank"], r"genre/machizukuri/akiyabank(/[^/]+)?/?(\?.*)?$", r"daisen\.lg\.jp/(archive|docs)/[^ ]+$"),
    "ak_noshiro": (["https://www.city.noshiro.lg.jp/sangyo/iju-teiju/akiya-bank/10074"], r"akiya-bank/?$", r"noshiro\.lg\.jp/sangyo/iju-teiju/akiya-bank/\d+$"),
    "ym_shirataka": (["https://shirataka-iju.jp/house/index.html"], r"shirataka-iju\.jp/house/index--[0-9a-f]+\.html$", r"shirataka-iju\.jp/log/index--[^/]+\.html$"),
    "ym_yuza": (["https://www.yuza-iju.com/category/akiyabank/buy/", "https://www.yuza-iju.com/category/akiyabank/rent/"], r"yuza-iju\.com/category/akiyabank/(buy|rent)/page/\d+/?$", r"yuza-iju\.com/no-\d+[^/]*/?$"),
    "mg_tome": (["https://www.city.tome.miyagi.jp/jyutakutoshi/shisejoho/ijuteju/bank/akiyabank/index.html"], r"^$", r"akiyabank/documents/no(110|14|41)_gaiyou[^/]*\.pdf$"),
    "mg_shichi": (["https://www.town.shichikashuku.miyagi.jp/its/news.cgi?act=house"], r"^$", r"its/files/(1774917158|1748226280|1779261701)\.pdf$"),
    "mg_osaki": (["https://osaki-ijyu-support.jp/category/%E7%A9%BA%E3%81%8D%E5%AE%B6/", "https://osaki-ijyu-support.jp/category/%E7%A9%BA%E3%81%8D%E5%AE%B6%EF%BC%88%E5%80%8B%E4%BA%BA%E5%8F%96%E5%BC%95%EF%BC%89/"], r"osaki-ijyu-support\.jp/category/[^/]+/page/\d+/?$", r"osaki-ijyu-support\.jp/(akiya-[0-9-]+|%e3%80%90[^/]+)/?$"),
    "mg_kawasaki": (["https://www.town.kawasaki.miyagi.jp/site/bukken/list33-159.html", "https://www.town.kawasaki.miyagi.jp/site/bukken/list34-160.html"], r"site/bukken/list3[34]-1[56][09](_\d+)?\.html$", r"town\.kawasaki\.miyagi\.jp/site/bukken/\d+\.html$"),
    "mg_kurihara": (["https://www.kuriharacity.jp/welcome/li/100/all.html"], r"^$", r"kuriharacity\.jp/welcome/060/\d+/PAGE\d+\.html$"),
    "mg_shiroishi": (["https://www.city.shiroishi.miyagi.jp/site/tju/list33-134.html"], r"site/tju/list33-134(_\d+)?\.html$", r"shiroishi\.miyagi\.jp/site/tju/\d{5}\.html$"),
    "iw_sumita": (["https://www.town.sumita.iwate.jp/docs/2015022400439/"], r"^$", r"docs/2015022400439/files/(akiya26-2|202408akiya27)\.pdf$"),
    "iw_hachi": (["https://www.city.hachimantai.lg.jp/site/ijyu-4/1816.html"], r"^$", r"hachimantai\.lg\.jp/uploaded/attachment/25715\.pdf$"),
    "ao_gosho": (["https://www.city.goshogawara.lg.jp/ijuu/akiya/goshoakiya.html", "https://www.city.goshogawara.lg.jp/ijuu/akiya/tsugaruakiya.html"], r"^$", r"goshogawara\.lg\.jp/ijuu/akiya/files/(240|262)\.pdf$"),
    "km360": (["https://kumamoto-akiya360.jp/list/"] + [f"https://kumamoto-akiya360.jp/list/page/{i}/" for i in range(2, 32)], r"^$", r"kumamoto-akiya360\.jp/property/p\d+/?$"),
    "sg_taku": (["https://yururitaku.jp/property/"] + [f"https://yururitaku.jp/property/page/{i}/" for i in range(2, 8)], r"^$", r"yururitaku\.jp/property/\d+/?$"),
    "kg_shodo": (["https://www.town.shodoshima.lg.jp/cgi-bin/recruit.php/2/list"] + [f"https://www.town.shodoshima.lg.jp/cgi-bin/recruit.php/2/list?page={i}" for i in range(2, 6)], r"^$", r"shodoshima\.lg\.jp/cgi-bin/recruit\.php/2/detail/\d+"),
    "kg_tonosho": (["https://www.town.tonosho.kagawa.jp/gyosei/iju/akiyabanku2/1510.html"], r"^$", r"(tonosho\.kagawa\.jp/gyosei/iju/akiyabanku2/(1510/)?\d+\.html$|\.pdf$)"),
    "kg_zentsuji": (["https://www.city.zentsuji.kagawa.jp/site/ijyu/akiya.html"], r"^$", r"(zentsuji\.kagawa\.jp/site/ijyu/\d+\.html$|\.pdf$)"),
    "kg_kotohira": (["https://www.town.kotohira.kagawa.jp/site/ijyuu/list138-411.html"], r"^$", r"(kotohira\.kagawa\.jp/site/ijyuu/\d+\.html$|\.pdf$)"),
    "mie_list": ([f"https://www.ijyu.pref.mie.lg.jp/bank/page/{i}/" for i in range(1, 43)], r"^$", r"^$"),
    "wk_list": ([f"https://www.wakayamagurashi.jp/house/search/pages/{i}" for i in range(1, 32)], r"^$", r"^$"),
    "wk_open": ([f"https://www.wakayamagurashi.jp/house/search/pages/{i}?%E5%85%AC%E9%96%8B%E4%B8%AD=on" for i in range(1, 30)], r"^$", r"^$"),
    "gf_mino": (["https://npomino.jp/property"], r"/property(/page/\d+)?/?$", r"/property/\d+/?$"),
    "gf_shirakawa": (["https://shirakawa-ijuu.com/akiya-bank"], r"/akiya-bank(/page/\d+)?/?$", r"/akiya-bank/[^/?#]+/?$|/akiya/[^/?#]+/?$"),
    "gf_yaotsu": (["https://akiya-yaotsu.jp/akiyabank"], r"/akiyabank(/page/\d+)?/?$|/akiyabank\?", r"/akiyabank/[^/?#]+/?$"),
    "gf_hichiso": (["https://www.hichiso.jp/top/kanko/settled/akiya2/"], r"/akiya2/(page/\d+/)?$", r"/akiya2/[^/]+/?$|/akiya/.+\.pdf$"),
    "gf_kani": (["https://www.city.kani.lg.jp/24347.htm"], r"^$", r"/item/\d+\.htm"),
    "gf_motosu": (["https://www.city.motosu.lg.jp/iju/0000000178.html"], r"^$", r"\.pdf$|/iju/\d{10}\.html$"),
    "gf_yamagata": (["https://www.city.yamagata.gifu.jp/site/yamanavi/4855.html"], r"^$", r"\.pdf$|/yamanavi/\d+\.html$"),
}


# 一覧だけ取る県で、詳細ページのURLを一覧に残す
KEEP_LINKS = {"mie_list": r"/bank/\d+/?$", "wk_list": r"/house/search/\d+$", "wk_open": r"/house/search/\d+$"}


def run(name, cap_list=60, cap_detail=260):
    starts, lpat, dpat = SITES[name]
    hosts = {urllib.parse.urlparse(s).netloc for s in starts}
    q, seen, lists, dets = list(starts), set(starts), [], []
    dq = []
    while q and len(lists) < cap_list:
        u = q.pop(0)
        try:
            rec, links = page(u)
        except Exception as ex:
            lists.append({"url": u, "error": str(ex)[:200]}); continue
        finally:
            time.sleep(0.6)
        lists.append({"url": rec["url"], "body": rec.get("body", "")[:40000]})
        if name in KEEP_LINKS:
            lists[-1]["links"] = [[t, h] for t, h in links if re.search(KEEP_LINKS[name], h)]
        print("list", len(lists), u[:100], flush=True)
        for t, h in links:
            if h in seen or not h.startswith("http"):
                continue
            host = urllib.parse.urlparse(h).netloc
            if re.search(dpat, h) and (host in hosts or h.lower().endswith(".pdf") or name in ("akaiwa",)):
                seen.add(h); dq.append((h, t))
            elif host in hosts and re.search(lpat, h):
                seen.add(h); q.append(h)
    for h, t in dq[:cap_detail]:
        try:
            rec, links = page(h)
            rec["text"] = t
            if rec.get("ct") == "html":
                rec["links"] = [[a, b] for a, b in links if re.search(r"\.pdf$|\.jpe?g$|\.png$|間取|図面", a + b, re.I)][:60]
            dets.append(rec)
        except Exception as ex:
            dets.append({"url": h, "text": t, "error": str(ex)[:200]})
        print("detail", len(dets), h[:100], flush=True)
        time.sleep(0.6)
    return {"list": lists, "details": dets}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for n in sys.argv[1].split(","):
        try:
            res = run(n, 100, int(sys.argv[2])) if len(sys.argv) > 2 else run(n)
        except Exception as ex:
            res = {"error": str(ex)}
        (OUT / f"{n}.json").write_text(json.dumps(res, ensure_ascii=False, indent=0), encoding="utf-8")


if __name__ == "__main__":
    main()
