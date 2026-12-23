#!/usr/bin/env python3
"""
도매 최저가 비교 프로그램 v14.0 — Windows GUI
=============================================
tkinter 기반 데스크탑 프로그램. 파이썬만 설치되어 있으면 별도 설치 없이 실행 가능.
PyInstaller로 exe 변환 가능: pyinstaller --onefile --windowed wholesale_price_finder_v14.0.py

필요 패키지:
  pip install aiohttp beautifulsoup4
  pip install cryptography   (선택 — 비밀번호 강력 암호화. GC 프리미온 검색·계정 내보내기/가져오기엔 필수)
  pip install pillow         (선택 — 결과창 JPEG 이미지 표시. 없으면 PNG/GIF만 표시)

버전 정책 (v1.0부터 적용):
  - 기능 추가/변경 → 정수 버전업 (예: 1.0 → 2.0)
  - 사이트 추가     → 소수점 버전업 (예: 1.0 → 1.1)

변경 이력:
  v14.0 — 검색 결과 표를 사진/품명/용량/가격/가격·단위/플랫폼/품절여부 7열로 정리. 용량은
         포장당 개수·부피만("10정", "100ml", "10T*10"은 "100정") 표시하고 함량(650mg 등)은 품명에
         표시. 사이트가 주는 규격을 먼저 쓰고, 규격이 따로 없는 사이트(서울약사신협·팜스트리트·
         동아DAPmall 등)는 상품명에서 찾음. 가격/단위 = 가격 ÷ 용량("₩235/정", "₩54/ml"), 용량을
         모르거나 "10정+2정"처럼 불확실하면 "-". 검색·즐겨찾기·이미지 찾기는 원래 상품명 그대로.
         품절 행은 회색 글자. 순번·제조사 열은 표에서 뺌. 용량·가격/단위 열은 숫자 크기대로 정렬.
  v13.0 — 띄어쓰기 대체 검색(모든 사이트). 어떤 사이트가 0건이고 검색어에 띄어쓰기나 한글↔숫자
         경계가 있으면 ① 붙여 쓴 검색어("아로나민 골드"→"아로나민골드"), ② 첫 단어로 검색한 뒤
         나머지 단어가 상품명에 모두 들어간 것만 남기기("타이레놀 500"→"타이레놀" 검색 후 "500"
         포함만) 순서로 한 번 더 찾는다. 결과가 있는 사이트는 요청을 더 보내지 않음. 대체 검색으로
         찾은 사이트는 결과 요약에 "(재검색: …)"로 표시. 사이트마다 띄어쓰기 처리 방식이 달라
         (서울약사신협은 글자 그대로 부분일치 — v12.1) 같은 검색어가 어떤 곳에서만 0건이 되던 문제 대응.
  v12.1 — 서울약사신협 검색이 가끔 0건으로 나오던 문제 수정. 이 사이트는 검색어를 상품명에
         글자 그대로(부분일치) 찾아서 "아로나민 골드"·"비타민 C"·"타이레놀500"처럼 띄어쓰기나
         중간 글자가 다르면 0건이었음(실측, 붙여 쓰면 정상). 사이트가 %를 와일드카드로 받는 것을
         확인해, 공백·하이픈·점·슬래시와 한글↔숫자 경계를 %로 바꿔 보냄("타이레놀 500"→
         "타이레놀%500"). 로그인 세션이 없을 때 사이트가 alert('로그인이 필요합니다')만 돌려주던
         응답을 "0건" 대신 로그인 오류로 표시.
  v12.0 — 계정 목록 내보내기/가져오기(다른 PC로 이식). 사이트 관리 탭에 "📤 계정 내보내기"·
         "📥 계정 가져오기" 버튼 추가. 저장된 비밀번호는 PC별 키 파일(~/.wholesale_finder_key)로
         암호화돼 config.json만 옮기면 풀리지 않으므로, 내보낼 때 사용자가 정한 암호로 다시
         암호화한 .wpfcred 파일을 만든다(scrypt 키 유도 + AES-256-GCM). 가져올 때 같은 암호를
         입력하면 복호화해 이 PC의 키로 다시 암호화해 저장. 암호가 틀리면 오류 표시. 사이트는
         내장 ID → 이름 순으로 매칭, 이미 계정이 있는 사이트는 덮어쓸지 묻고, 이 PC에 없는
         사용자 추가 사이트는 사이트 설정째 추가.
  v11.7 — 비밀번호가 한글로 저장되는 문제 대응(팜페이몰 "비밀번호가 일치하지 않습니다" 등). Tk 입력칸은
         한/영 키가 한글 상태면 "qwer"를 "ㅂㅈㄷㄱ"로 받는데 ● 표시라 보이지 않음. 저장 시 한글이
         섞였으면 두벌식 기준 영문 변환을 제안, 로그인 설정 창에 "비밀번호 표시" 추가, 로그인
         테스트 실패 시 저장된 비밀번호에 한글이 있으면 다시 입력하라고 안내. 동성몰 로그인에
         브라우저와 같은 X-CSRF-Token 헤더 추가, code 700은 아이디·비번 불일치 공통임을 표시.
  v11.6 — 사이트 추가: GC 프리미온(premion.gccorp.com, GC녹십자 자체 몰). Vue SPA로 모든 /api
         요청·응답이 AES 암호화(전송 AES-256-CBC + 로그인 필드 PBKDF2/AES-128). 로그인 POST
         /api/base/auth/login(userID 암호화 객체 + password SHA-256 hex, 응답 token → "Bearer+" 헤더), 검색 POST
         /api/product/getProductTotalList(가격 없음) + 품목별 가격 /api/product/productOrgQtySale
         (수량별 할인 단가). 품절은 IsSoldOutProduct. cryptography 패키지 필요. 실계정으로 확인.
         PremionCrawler.
  v11.5 — 사이트 추가: 동화eMall(www.dw1897.co.kr/emall, 동화약품 자체 몰). JSON API 구조.
         로그인 POST /emall/proxy/logimax/auth/login(coakey=USER_CO_LOGIN_R_001, IN_USER_ID/
         IN_PASSWD 평문, 성공 data[0].OUT_CODE="2"), 검색 POST .../coa/extstore
         (coakey=USER_PRODUCT_R_001, IN_JOB=ALL, IN_SEARCH_NM). 품절은 SOLD_OUT_YN="Y",
         "담당자 문의" 상품(ASSIGN_YN="Y", 0원·주문 불가)도 품절로 표시. 실계정으로 확인.
         DongwhaEmallCrawler.
  v11.4 — 품절 판정 수정. 재고 값이 숫자 0이 아닌 "0"·"0.00"·"0개"·"1,200" 같은 문자열로 오면
         비교 오류·변환 실패로 상품이 빠지거나(바로팜·HMP몰·플랫팜) 재고 있음으로 남던 문제
         (광동몰 상세 재고 변환 실패 → 기본값 재고 있음, 동아DAPmall data-stockqty) 수정.
         공통 판정 BaseCrawler.stock_in(): 0 이하·"품절"/"재고없음" 문구 → 품절. 재고 수량을
         안 주는 사이트(유팜몰·새로팜·데시모네·팜스트리트·스마트팜·동아DAPmall·선미약품)는
         상품 요소의 품절 표시(문구·soldout 클래스·alt="품절" 아이콘)로 보조 판정("품절임박" 제외).
  v11.3 — 로그인 비밀번호 방어 수정. 비밀번호 앞뒤 공백을 저장·사용 시 제거(붙여넣기로
         섞인 공백 때문에 로그인 실패하던 경우 대비). 저장된 비밀번호를 풀 수 없을 때
         (다른 PC 설정 파일·키 파일 변경) "비밀번호 미설정" 대신 다시 입력하라는 안내를 표시.
  v11.2 — 사이트 추가: 선미약품(sunmepharm.com). Classic ASP 약품 웹주문시스템(WOS)
         공용 플랫폼, http 전용. 로그인 POST /Common/Certify/Login.asp(tx_id/tx_pw,
         페이지 pwdencyn='Y'일 때만 Base64 — 선미약품은 평문, 실패 응답 alert 실측).
         검색은 주문 페이지 /Service/Order/Order.asp(tx_physic). 결과 표 구조
         (tr.ln_physic, a.physic_nm, 머리글 th.titleN 이미지 → 열 이름 매핑)는
         공개 Order.js·style.css·머리글 이미지로 추정 — 실계정 캡처 전이라 상품을
         못 찾으면 응답을 debug 폴더에 저장. SunmePharmCrawler.
  v11.1 — 창을 좁히면(약 980px 미만) 검색 줄 오른쪽의 "이미지 숨기기"·"검색" 버튼이
         잘리던 문제 수정. pack은 공간이 모자라면 나중에 배치한 위젯부터 줄이는데
         검색어 입력창 → 정렬 → 품절 제외 → 이미지 → 검색 순으로 왼쪽부터 배치해
         버튼이 먼저 잘렸음. 버튼·옵션을 오른쪽부터 먼저 배치하고 입력창을 마지막에
         배치해, 좁아지면 입력창만 줄어듦(기본 폭 30자 → 12자, 남는 폭은 계속 차지).
  v11.0 — 표 가로 스크롤바 추가. 기본 창 크기(960x700)에서 검색 결과 표의 열 너비
         합(약 930px)이 표 영역(약 890px)보다 커서 오른쪽 '재고' 열이 잘리고, pack
         배치 탓에 세로 스크롤바도 창 밖으로 밀려 안 보였음(Xvfb 실측). 결과·즐겨찾기·
         사이트 관리 표를 grid 배치로 바꿔 세로 스크롤바를 항상 보이게 하고, 열이 다
         안 보일 때만 하단에 가로 스크롤바가 나타나 좌우로 이동 가능.
         첫 실행 창 크기도 고정 960x700 대신 결과 표 열이 다 보이는 너비(위젯 요청
         크기로 계산, 이미지 열 포함)로 화면 가운데에 띄움. 화면이 더 좁으면 화면에 맞춤.
         결과 표는 상품명 열만 창 너비에 따라 늘고 줄며(최소 200px) 나머지 열은 폭 고정
         — 좁아지면 열을 짓눌러 글자를 자르는 대신 가로 스크롤바로 이동. 이미지 열을
         켜고 끌 때 열 너비를 다시 맞춤(Tk가 늘려 둔 열을 줄이지 않아 오른쪽 열이 밀렸음).
  v10.1 — 사용자 이미지 진단 파일('쏠라' 검색) 반영.
         - 이미지가 실패(403/404 등)하면 다음 후보로 넘어감: 자체 이미지 → 자체 대체
           주소(Product.image_alts) → 약학정보원/드럭인포 → 다른 도매 사이트. v10.0은
           자체 이미지 주소가 있으면 실패해도 대체하지 않았고, 실패한 이미지를 다른
           상품의 대체 이미지로 빌려주기도 했음(바로팜·스마트팜에 광동몰 403 이미지).
         - 광동몰: CloudFront(d2vo4q2nx9xc96.cloudfront.net)가 403인 이미지도 같은 경로를
           kdshop.co.kr에서 받으면 200(실측) → 대체 주소로 추가. ".../goods/small/527869"
           처럼 파일명 없이 상품번호로 끝나는 주소는 이미지 없음(사이트도 no_145.gif).
         - 스마트팜: 목록의 /FileFolder/Product_smartpharm/... 이미지는 사이트에서도 404
           (브라우저는 no36.gif), 같은 파일이 www.aropamall.co.kr/FileFolder/Product/...에
           있음(진단 파일 2건 실측 200) → 아로파몰 주소 우선, 원래 주소는 대체.
         - 상품명 매칭: 짧은 이름 최소 4자 → 3자("쏠라씨"↔"쏠라씨정"), 같은 이름 후보
           중 괄호 안 맛·용도 표시가 같은 이미지 우선("쏠라씨(블루베리)"엔 블루베리).
         - 참고: '쏠라씨'는 약학정보원·드럭인포 모두 검색 결과 0건(실측) — 다른 도매
           사이트 이미지로 대체됨.
  v10.0 — 사용자 이미지 진단 파일('모드콜' 검색) 분석 결과 반영.
         - (버그) 이미지가 "이미지 해석 실패"로 안 보이던 원인: v9.0이
           resp.content.read(3MB)로 받았는데, 이 함수는 '지금 도착한 만큼'(약 16KB)만
           돌려줌 → 큰 이미지가 잘려 Pillow가 truncated 오류. 실측: 진단 파일의
           health.kr/바로팜/플랫팜 이미지 5개 모두 16KB만 받으면 실패, 끝까지 받으면
           정상(JPEG/BMP/PNG). iter_chunked로 끝까지(최대 8MB) 받도록 수정 — 광동몰·
           새로팜·바로팜·플랫팜 이미지가 이 버그로 안 보였음.
         - (기능) 이미지 주소가 없는 상품에 대체 이미지 표시. 서울약사신협은 목록에
           상품 이미지가 아예 없고(진단 샘플: 재고 버튼 jaego.gif뿐), 바로팜도 상품
           묶음 중 첫 상품만 이미지를 줌. 우선순위: 자기 이미지 → 약학정보원(health.kr)
           → 드럭인포(druginfo.co.kr) → 다른 도매 사이트의 같은 상품 이미지.
           · 약학정보원: 공개 API GET /api/searchDrug?drugName= (사이트 JS로 확인)의
             pack_img(포장)·drug_pic(낱알). 드럭인포: GET /search2/search.aspx?q=(EUC-KR)
             결과의 pro-img-link "pid,파일명" → druginfo.co.kr/drugimg/파일명 (사이트 JS
             확인). 둘 다 로그인 불필요(실측). DrugImageFinder, 결과는
             image_lookup_cache.json에 캐시(찾음 30일·없음 7일), 표시 후 백그라운드 검색.
           · 상품명 비교 키(product_name_key): 괄호·규격·구분자 뒤를 떼고 비교 — 같으면
             우선, 아니면 포함 관계 + 길이 비율 0.7 이상. 앞에 제조사 약칭이 붙은 이름
             ("종근 모드콜노즈시럽")은 뗀 이름으로도 검색.
           · 진단 파일엔 "<출처> 대체 이미지"로 표시.
         - 팜페이몰: 이미지 없는 상품은 img2가 파일명 없는 "/imageFiles/product"로 옴
           → 요청 시 10초 시간 초과. 파일명 없는 경로는 주소 없음으로 처리.
         - 새로팜: lazy-load 속성·상대 주소 공통 처리 적용.
         - 진단 샘플: 이미지 주소가 없는 상품의 원본을 우선 저장, 바로팜·팜페이몰·
           새로팜도 샘플 저장(이번 진단 파일엔 샘플이 없어 구조 확인 불가였음).
  v9.0 — 결과창 이미지 개선 (서울약사신협·스마트팜·플랫팜·팜스트리트·광동몰·동성몰
         이미지 미표시 신고 대응).
         - 이미지를 받을 때 그 사이트 검색 세션의 로그인 쿠키를 함께 보냄(로그인해야
           보이는 이미지 대응). 쿠키는 SearchResult.img_cookies로만 전달되며 웹 API
           응답·진단 파일엔 값이 나가지 않음(진단 파일엔 쿠키 이름만).
         - 이미지 주소 처리 공통화: BaseCrawler.pick_img_src(lazy-load 속성
           data-original/data-src/ec-data-src 우선, data URI·로딩 gif·no36/no_54
           플레이스홀더 제외), abs_img_url("//host"·"/a"·"../a" 모두 urljoin),
           first_img_url(아이콘·버튼 img 건너뜀). search_site에서 남은 상대 주소도
           상품 주소 기준 절대 주소로 바꿈(v8은 http로 시작하지 않으면 버렸음).
         - 사이트별:
           · 팜스트리트: 이미지가 "//image.pharm-street.com/..." 형태(공개 페이지
             실측)인데 "/"로 시작한다고 BASE를 붙여 "https://www.pharm-street.com//
             image..."로 깨뜨렸음(실측: 깨진 주소 302 HTML, 정상 주소 200 이미지).
             dl 안에 img가 없으면 상품 하나만 감싼 부모에서 찾음.
           · 플랫팜: 이미지 호스트를 api.platpharm.co.kr/images/(404)에서
             cdn.platpharm.co.kr로 변경 — 사이트 JS(NEXT_PUBLIC_CDN_URL||
             "https://cdn.platpharm.co.kr", 이미지 = CDN + "/" + 경로)로 확인.
           · 광동몰: input#gImgFullpath는 사이트 JS상 분석 태그용 값(imgPath + "/" +
             IMG — 이미지 없으면 "/"로 끝남, 상대 경로 가능)이라 화면 썸네일 img를
             우선 사용하고 hidden 값은 보조로만.
           · 스마트팜: 목록 페이지 기준 상대 주소("../")도 처리, 아이콘 img 건너뜀.
           · 동성몰: lazy-load 속성 공통 처리 + 쿠키 전달.
           · 서울약사신협: 목록 행에 img가 있으면 사용(행 구조 미확인).
         - 진단: 이미지가 안 보이는 사이트를 상태줄에 사유와 함께 표시(예: "팜스트리트
           5/5(HTTP 302)", "주소 없음", "이미지 아님(text/html)", "시간 초과")하고,
           debug/이미지진단_*.txt에 상품별 주소·사유와 첫 상품 원본(목록 HTML/JSON)을
           저장 — 로그인 후에만 보이는 목록 구조를 확인해 사이트별로 보완하기 위함.
  v8.1 — 팜페이몰: 결과가 있는 제품도 '오류'로 뜨던 문제 수정. 검색 응답의
         returnMapper.rtnCode가 "OK"가 아니면 전부 오류로 처리했는데, 사이트
         JS(Jdins.sendAjaxJson)는 rtnCode=="ERR"만 오류로 보고 성공 코드는 API마다
         다름("OK"는 로그인 API 기준, 프레임워크엔 "0000"도 사용). 상품 배열이
         있으면 코드와 무관하게 성공, 상품이 없을 때만 ERR/E코드를 오류로 표시
         (E9999·rtnURL=/isLogin.aspx는 세션 종료 안내 — 비로그인 실측). 함께
         보완: 응답 앞 BOM 허용, 2페이지 이후 실패 시 1페이지 결과 유지,
         minprice/stocksum의 "180.00"·"1,200" 형태 정수 변환.
  v8.0 — UI 개선 2건.
         - 전체 테마를 어두운 남색 계열에서 밝은 톤(연회색 배경·흰 카드/표·진한
           글자)으로 변경. 입력창·메모장·요약 카드에 얇은 테두리를 넣어 밝은
           배경에서도 구분되게 함. 대화상자(사이트 수정/로그인 설정)도 같은 테마.
         - 검색 결과 표에 상품 이미지(썸네일) 열 추가. 검색 바의 "🖼 이미지
           숨기기/보기" 버튼으로 켜고 끔(재검색 없이 즉시 적용, 상태는
           config.json settings.show_images에 저장). 이미지는 결과 표시 후
           백그라운드에서 동시 8개씩 받아 오며(사이트 Referer 포함, 10초 제한)
           한 번 받은 이미지는 캐시해 정렬·품절 제외·토글 시 다시 받지 않음.
           JPEG 표시는 Pillow 필요(없으면 PNG/GIF만 표시하고 상태줄에 안내).
  v7.4 — 실사용 오류 3건 수정 (사용자 진단 파일 + 사이트 JS로 원인 확인).
         - 동성몰: 검색 결과가 없을 때 페이지 문구가 "상품이 존재하지 않습니다."
           (div.goods_no_data) + "검색결과 0 개"인데 이를 못 알아봐 0건을 "사이트
           구조 변경" 오류로 표시하던 문제 수정.
         - 대웅더샵: /contents/search는 Pages Router 페이지로 SSR HTML에 상품이
           없고(로딩 아이콘만), 목록은 로드 후 POST sonic-feapi.shop.co.kr/userfe/
           api/v1/userfe/main/search/groups를 userAccessToken 쿠키로 Bearer 인증해
           불러옴. HTML/RSC 파싱(항상 실패)을 이 API 직접 호출로 교체.
         - 팜페이몰 "로그인은 되는데 검색이 안 됨" 수정. 로그인 확인 페이지
           (/login_confirm.aspx)가 서버 쿠키가 아니라 JS(jdins.setCookie)로
           loginHash·userCode 쿠키를 심는데, JS를 실행하지 않는 앱에선 두 쿠키가
           빠져 검색 요청이 302 → /logOutDiscon.json으로 튕기고 조용히 0건이 됐음
           (비로그인 실측 + 사이트 JS 확인). 같은 쿠키를 브라우저와 동일하게
           (path=/, encodeURIComponent) 직접 설정하고, 메인 페이지 접근으로 로그인을
           검증하며, 세션이 끊기면 0건 대신 오류로 표시.
  v7.3 — 사이트 추가: 팜페이몰(pharmpaymall.com). ASP.NET + 자체 JDINS 프레임워크.
         로그인(POST /loginChk.json, 필드 userid/userpwd, 응답 returnMapper.rtnCode
         == "OK" 성공 → rtnURL /login_confirm.aspx 이동)과 검색(POST
         /usr/UPT/UPT001R1.json, form 값 pageInfo/formData가 JSON 문자열, 응답
         goodsnm/stand/syncodenm/minprice/stocksum)은 실계정 DevTools 캡쳐로
         확인. 페이지당 14개, 최대 5페이지 수집 후 최저가 정렬. 상품 상세 GET
         주소는 미확인이라 링크는 사이트 홈. 내장 사이트 15개.
  v7.2 — 사이트 추가: 동성몰(dspmall.kr). NHN Commerce(고도몰5, moment 스킨)
         기반 B2B 발주몰. 로그인(AJAX POST /member/login_ps.php, 필드 loginId/
         loginPwd, 실패 시 응답 JSON에 code/message)은 공개 로그인 폼·JS로 확인.
         검색(GET /goods/goods_search.php?keyword=)과 결과 구조(div.item_cont >
         .item_name / .item_price, 이미지는 lazy-load라 data-original)는 실계정
         DevTools 캡쳐로 확인. 상세 링크가 "../goods/..." 상대경로라 urljoin으로
         절대주소화. 품절은 li.item_soldout / .item_soldout_bg / 아이콘
         alt="품절"로 판정(실캡쳐 확인). 내장 사이트 14개.
  v7.1 — 광동몰(kdshop.co.kr) 추가 — 전용 크롤러 KDShopCrawler. 실계정 DevTools
         캡처로 확인한 스펙: 로그인 POST /member/login_act.do(id, xpw 평문 — 로그인
         화면의 reCAPTCHA는 클라이언트 검사뿐이라 서버 검증 없음, 성공 시
         MEMBER_TOKEN 쿠키 발급), 검색 GET /goods/category.do?stype=all&sword=,
         재고는 상세 GET /goods/list_detail.do의 업체별 data-stock으로 확인.
  v7.0 — 사이트 관리 탭의 "사이트 추가" 버튼 제거(데스크탑·웹 모두, 웹 POST /api/sites
         API도 제거). 사이트마다 로그인·크롤링 방식이 달라 수동 추가가 의미 없으므로
         사이트는 코드에 내장 크롤러로만 추가. 기존 사이트 수정/로그인 설정/삭제는 유지.
  v6.0 — 웹 버전 추가(web/server.py). 이 파일의 크롤러·설정·암호화 코드를 그대로
         불러와 브라우저에서 검색/즐겨찾기/사이트 관리/로그인 테스트/메모장/설정을
         전부 사용 가능. 같은 config.json·memo.dat·암호화 키를 공유하므로 데스크탑
         앱과 번갈아 써도 됨. 이 파일 자체의 동작 변경은 없음.
  v5.0 — 검색 탭에 "품절 제외" 체크박스 추가. 켜면 재고 없는 상품을 결과
         테이블·요약 카드(총 결과/최저가)에서 숨기며, 재검색 없이 바로 적용됨.
         선택 상태는 config.json(settings.hide_soldout)에 저장돼 다음 실행에도 유지.
  v4.2 — 팜스트리트 "로그인 성공인데 검색 오류"의 근본 원인 수정. aiohttp가 '='가
         들어간 쿠키 값을 JSESSIONID="...="처럼 큰따옴표로 감싸 보내는데, 팜스트리트
         서버는 이를 다른 세션으로 보고 요청마다 새 세션을 발급 → 로그인 직후
         다음 요청부터 비로그인 상태가 됐음(사용자 진단 파일: retCd=C 후 비밀번호
         변경 페이지도 로그인 화면으로 튕김. 실서버에서 따옴표 유무만 바꿔 비교해
         확인). 쿠키를 브라우저처럼 원본 그대로 보내도록 전 사이트 공통 적용.
         팜스트리트 로그인 실패 시 요청별 리다이렉트·쿠키 흐름(값 마스킹)을
         debug/ 에 txt로 저장.
  v4.1 — 진단 파일 저장 기능 추가: 검색 결과를 해석하지 못하면 응답 HTML을
         프로그램 폴더의 debug/ 에 저장하고 오류 메시지에 경로를 표시(로그인
         후에만 보이는 페이지를 분석하기 위함).
         - 팜스트리트: "로그인 성공"인데 검색이 '오류'(빈 응답)로 뜨던 문제.
           retCd만 보고 성공 처리하던 것을 브라우저처럼 /main 접근(비로그인은
           302)으로 검증하고, retCd=C(비밀번호 변경 권유)는 변경 페이지를 거친 뒤
           세션이 제한되면 원인을 안내. 검색 요청을 헤더 검색 폼(#topSearch)의
           hidden 필드 그대로(top_searchField/top_sort 등) 보내도록 수정.
         - 대웅더샵: 실제로는 결과가 있는데 0건으로 뜨던 문제. the.shop.co.kr가
           Next.js App Router로 재배포돼 CSS Modules 해시 클래스가 바뀐 것으로
           보여 접두사(item_result_box__ 등)로 매칭, App Router RSC 페이로드
           (self.__next_f) 파싱 폴백 추가, 그래도 0건이면 진단 파일 저장.
  v4.0 — 스마트팜 검색이 로그인 상태에서도 항상 0건이던 버그 수정. 사용자
         DevTools 캡처 결과 브라우저는 상단 검색창으로 POST /Goods/Goods.asp를
         먼저 제출하고, 그 페이지 안 iframe이 GET /Goods/Goods_List.asp를
         Referer=Goods.asp로 불러옴. 앱은 Goods.asp를 건너뛰고 Goods_List.asp만
         호출해 상품 행이 없는 목록을 받고 있었음(요청 URL·상품 행 구조는
         브라우저와 동일함을 확인 — 캡처한 실제 행을 현재 파서가 정상 파싱).
         브라우저와 같은 2단계 흐름으로 변경, 검색어는 cp949로 인코딩. 서버
         오류·차단 응답(HTTP 503 등)을 "ID/비밀번호 확인"이나 조용한 0건으로
         오인하지 않고 HTTP 상태를 그대로 표시.
         (버그 수정이지만 v2.9 → v3.0 전례대로 소수점 9 다음은 정수 자리로 올림)
  v3.9 — 한미몰 "로그인 실패: DWR 세션 발급 실패" 수정. 사이트에 hmpmall.co.kr
         → www.hmpmall.co.kr 301 리다이렉트가 새로 생겨, aiohttp가 리다이렉트를
         따라가며 DWR POST를 GET으로 바꾸고 본문을 버림 → 서버가 "Failed to find
         parameter: batchId"로 거부. Chromium으로 실제 브라우저 요청을 캡처해
         확인 후 모든 주소를 www로 직접 사용. 성공 판정도 사이트 login.js와
         같게 isReceived/ipCheckSuccess 기준으로 바꾸고 휴면·IP 차단을 안내.
         드시모네 로그인을 브라우저 동작과 완전히 일치시킴: 제출 직전
         CheckCaptcha 호출 추가(실패 누적으로 캡차가 필요하면 원인을 명확히
         안내). 사이트 JS 재확인 결과 https에서는 비밀번호를 평문 그대로
         제출하므로 앱 요청은 브라우저와 동일 — 서버의 "아이디 또는 비밀번호가
         일치하지 않습니다."는 계정 정보 문제이며, 간편로그인(카카오/네이버 등)
         가입 계정은 사이트 비밀번호가 없어 ID/PW 로그인이 불가함을 안내.
  v3.8 — 실계정 로그인 테스트(8/12 성공)와 '유산균' 검색 결과로 확인된 오류 수정.
         - 대웅더샵: SSO 토큰 확인 API의 원본 응답 키는 "data"인데(사이트 JS
           헬퍼가 responseData로 감싸서 쓸 뿐) v3.5~3.7은 responseData를 찾아
           최종 이동 주소를 항상 못 찾음 → 세션 미완성 → 실계정도 "로그인 실패.
           ID/비밀번호를 확인하세요."로 떴음. data 키로 수정, 서비스 미연결
           (isServiceMapCompleted=false) 안내 추가, 로그인 판정을 "쿠키 개수"
           대신 the.shop.co.kr 홈이 로그아웃 페이지로 307되는지로 변경.
         - 팜스트리트: 사이트 JS는 retCd C(로그인 성공, 비밀번호 변경 권유)도
           로그인 성공으로 처리하는데 코드는 Y만 성공으로 봐서 "로그인 실패:
           Success"로 떴음. C를 성공으로, D는 휴면 계정 안내로 처리.
         - 바로팜: 검색 API가 standard/total_qty 등을 null로 주는 상품이 있어
           `'NoneType' object has no attribute 'strip'`로 사이트 전체 검색이
           실패했음. null 안전 처리 + 상품 단위 예외 처리.
         - 스마트팜/팜스트리트/대웅더샵: 로그인 세션이 없을 때 검색이 조용히
           0건이 되던 것을 오류로 표시(스마트팜은 로그인 페이지 이동 스크립트,
           팜스트리트는 빈 본문, 대웅더샵은 로그아웃 페이지 리다이렉트로 판별).
           스마트팜은 브라우저처럼 로그인 직후 메인 페이지를 한 번 방문.
  v3.7 — 전 사이트 '마스크' 검색 + 더미(틀린) 계정 라이브 테스트로 찾은 로그인
         판정 버그 일괄 수정. 틀린 계정인데도 "성공"으로 넘어가 오류 없이 0건이
         나오거나 엉뚱한 오류 문구가 뜨던 문제들:
         - 한미몰: DWR 3 CSRF 보호 때문에 로그인 요청이 계정 검증 전에
           'CSRF Security Error'로 거부되고 있었음(맞는 계정도 로그인 불가).
           HTTP 200만 보고 성공 처리 → 검색이 로그인 페이지로 리다이렉트되어
           "Expecting value..." JSON 오류가 표시됐음. __System.generateId로
           DWRSESSIONID를 발급받는 세션 핸드셰이크 추가, 응답의 auth:null/
           message로 실패 판정, 값은 engine.js와 같이 encodeURIComponent 인코딩.
         - 팜뉴트리션: 실패 응답(HTTP 200 + alert)을 성공으로 오판하던 판정
           수정. 또 상품 it_id가 "Z-HF016"처럼 영문/하이픈 포함인데 정규식이
           숫자만 받아 로그인 여부와 무관하게 검색이 항상 0건이던 버그 수정.
         - 드시모네: member_login_csrf는 로그인 페이지 HTML에 없고 /shop1/api/
           member/LoginSaveid 응답으로 발급되는 값이라 v3.6은 항상 빈 토큰을
           보냄 → HTTP 403을 성공으로 오판. 토큰 발급 경로 수정 + 로그인
           페이지로 되돌려 보내는지(alert 메시지 포함)로 실패 판정.
         - 대웅더샵: 실패 응답에 message가 없을 때 "로그인 실패: "로 사유가
           비어 보이던 문구 보완.
         - 계정 미설정 사이트: requires_login인데 아이디가 없으면 비로그인으로
           조용히 검색해 "0건⚠"만 뜨던 것을 "로그인 정보 미설정" 오류로 표시.
  v3.6 — 드시모네(hsaless.cafe24.com) 로그인이 항상 실패하던 버그 수정.
         DevTools로 실제 로그인 요청을 재캡쳐한 결과 세 가지가 틀려 있었음:
         (1) sLoginKey는 로그인 페이지에 박힌 고정값이 아니라
         /exec/front/Member/loginKey에서 시도마다 새로 발급받는 토큰인데
         기존 코드는 페이지 HTML/스크립트에서 정규식으로 찾으려 해 항상
         빈 문자열이었음, (2) 실제 폼에는 있는 필수 필드 member_login_csrf
         (JWT, 로그인 페이지의 hidden input)가 기존 코드엔 아예 없었음,
         (3) sIsSnsCheckid/ch_ref 필드에 실수로 다음 필드명 문자열
         "sProvider"/"checkoutToken"을 값으로 넣고 정작 sProvider/
         checkoutToken 필드 자체는 빠져 있었음. 세 가지 모두 수정 —
         loginKey 발급 요청 추가, member_login_csrf 추출/전송 추가,
         필드 구성을 실제 캡처와 동일하게 정리.
  v3.5 — 대웅더샵 로그인이 실제로는 항상 실패 처리되던 버그 수정. mimsLogin
         성공 응답이 돌려주는 mims-account.shop.co.kr/login/direct?ot=...는
         정적 export된 Next.js SPA 셸이라 서버 HTML에 리다이렉트 정보가 전혀
         없어(meta refresh/JS 리다이렉트 둘 다 없음) 기존의 HTML 스크래핑
         기반 리다이렉트 추적 로직이 애초에 성립할 수 없는 구조였음. 해당
         페이지의 JS 번들을 역공학해 실제로는 별도 REST API
         (GET mims-account.shop.co.kr/apis/auth/login/direct?ot=<토큰>)를
         호출해야 함을 확인하고, 그 API를 직접 호출한 뒤 반환되는
         redirectURLWithStNMk를 GET하도록 로그인 로직을 교체. 무효 토큰으로
         실패 응답 형태(HTTP 400, errorCode "A206")는 직접 테스트로 확인했으나
         샌드박스에 실 계정이 없어 성공 경로의 최종 쿠키 설정까지는 실 계정
         테스트로 재확인 필요.
  v3.4 — 스마트팜 로그인이 실제로는 항상 실패 처리되던 버그 수정. 로그인 폼이
         화면에 안 보이는 iframe(name="Login_iFrm")으로 제출되는 구조라
         Login_Proc.asp 응답에는 "Logout.asp"/"로그아웃" 같은 페이지 텍스트가
         아예 없어서 기존 판정 로직이 항상 실패로 오판하고 있었음. 사용자가
         실제 계정으로 성공/실패 두 응답을 직접 캡처해 확인한 결과, 진짜 판정
         기준은 iframe 안 스크립트: 성공 시
         `parent.location.replace('/')`(부모 창을 메인 화면으로 이동), 실패 시
         이 대신 `alert('아이디 또는 비밀번호가 잘못되었습니다.')`만 뜸.
         판정 기준을 `parent.location.replace(` 포함 여부로 교체.
  v3.3 — 유팜몰 로그인이 실제로는 항상 실패 처리되던 버그 수정. 사용자가 실제
         계정(정상 비밀번호 vs 의도적으로 틀린 비밀번호)으로 직접 재현해
         DevTools로 확인한 결과, v3.0에서 도입한 `var isLogin = "true"/"false"`
         판정 기준이 애초에 틀린 전제였음 — 이 값은 페이지 소스에 그냥
         "false"로 고정 박혀있는 placeholder라 실제 로그인 성공 여부와
         무관함(정상 로그인해도 "false"로 나타남). 실제 성공/실패는 응답에
         포함되는 클라이언트 리다이렉트 스크립트로 구분됨: 성공 시
         `location.href='/?type=2'`(정상 로그인된 메인 화면으로 이동),
         실패 시 이 리다이렉트 없이 `alert('회원 정보가 일치하지
         않습니다...')`만 뜸. 판정 기준을 이 리다이렉트 존재 여부로 교체.
  v3.2 — 팜뉴트리션(pharmnutrition.co.kr) 검색 결과 0건 버그 수정. 사이트가
         Tailwind 기반 테마로 전면 개편되면서 검색 목록 URL이
         `/shop/list_all.php?stx=`에서 `/shop/search.php?q=`로 바뀌어 있었는데
         PharmNutritionCrawler는 여전히 옛 URL/파라미터로 요청하고 있어
         it_id를 하나도 못 뽑고 조용히 0건이 되던 것으로 확인됨(DevTools로
         재확인). 상품 상세 페이지(item.php?it_id=)의 sit_title/it_price/
         it_send_cost_display 구조는 리뉴얼 후에도 그대로 유지되고 있어
         해당 파싱 로직은 변경 없음. SEARCH_URL과 쿼리 파라미터명을 새
         엔드포인트로 수정.
  v3.1 — 새로팜(saeropharm.com) 로그인이 실제로는 안 되고 있던 버그 수정.
         DevTools로 재확인한 결과 1단계 로그인 응답(flag=="4")은 아이디/
         비밀번호 확인만 통과했다는 뜻일 뿐이고, 응답에 같이 오는
         `returnUrl`(OTP 토큰 포함 `loginCheckUsingEncryptOTP.do?...`)을
         한 번 더 GET해야 실제 인증 세션이 완성되는 2단계 SSO 구조였음
         (대웅더샵과 동일 패턴). 기존 코드는 flag=="4"만 보고 바로 로그인
         성공 처리해 실제 세션은 완성되지 않은 채 검색이 진행되었고, 사이트가
         비로그인 요청에 "로그인이 필요합니다" 알럿만 띄우고 상품 목록
         자체를 내려주지 않아 조용히 0건이 되던 것으로 확인됨(ID/PW를
         정확히 입력해도 재현됨). `returnUrl` GET을 로그인 절차에 추가.
  v3.0 — 유팜몰(upharmmall.co.kr) 로그인이 실제로는 안 되고 있던 버그 수정.
         DevTools로 재확인한 결과 응답 HTML에 "mypage"/"logout" 문자열이
         비로그인 상태에도 항상 포함되어 있음(정적 "/Mypage/..." 링크들,
         Logout() 함수의 "/Member/LogOut.aspx" 참조) — login()의 성공 판정이
         이 문자열 존재 여부였는데 항상 True가 되어 로그인 실패도 성공으로
         오판, 실제로는 비로그인 세션으로 검색해 조용히 0건이 되던 것으로
         추정. 서버가 실제 로그인 여부에 따라 다르게 렌더링하는
         `var isLogin = "true"/"false";` 값으로 판정하도록 수정. 상품 목록
         파싱도 `tr[data-idx]`가 우측 공급사별 가격 패널과 겹치는 문제를
         `#tbodyProdList tr[data-idx]`로 좁혀 명확화. 로그인 폼 필드도 실제
         캡처와 대조해 미전송 필드(ex_chk) 제거.
  v2.9 — 스마트팜(smartpharm.co.kr) 로그인이 실제로는 안 되고 있던 버그 수정.
         DevTools로 재확인한 결과 로그인 폼은 /Login/Login_Proc.asp로 POST되는데
         SmartPharmCrawler는 폼이 표시되는 페이지인 /Login/Login.asp에 그대로
         POST하고 있었음. 사이트 홈페이지 네비게이션에 "로그아웃" 문자열이
         로그인 여부와 무관하게 항상 포함돼 있어(정적 메뉴 항목) login()의
         성공 판정 로직이 이를 로그인 성공으로 오판, 예외 없이 넘어간 뒤
         실제로는 비로그인 세션으로 검색해 상품이 0건으로 나오던 것으로 추정.
         LOGIN_URL을 Login_Proc.asp로 수정하고, 실제 캡처된 폼 필드
         (reURL/UserID/UserPW)만 전송하도록 로그인 데이터도 정리.
  v2.8 — 서울약사신협(cupharm.kr) 검색 결과 상품명이 "슝猷⑥걸꼘..." 식으로
         깨져 나오던 버그 수정. v2.2에서 cp949(EUC-KR)로 확인됐던 응답
         인코딩이 이후 사이트 측에서 UTF-8로 바뀐 것으로 보이는데, 크롤러는
         여전히 cp949로 고정 디코딩하고 있어 UTF-8 응답을 cp949로 오판해
         읽으면서 한글이 깨졌음(디코딩 자체는 실패하지 않아 UnicodeDecodeError
         없이 조용히 깨진 문자열만 나옴). CupharmCrawler에 UTF-8을 우선
         시도하고 실패 시에만 cp949로 폴백하는 _decode() 헬퍼를 추가해
         login()/search() 모두 이를 사용하도록 수정.
  v2.7 — 내장 사이트가 generic → 전용 크롤러로 업그레이드된 뒤에도 예전에
         저장된 config.json에서는 계속 generic으로 남아있던 버그 수정.
         load_config()의 "누락된 내장 사이트만 추가" 로직은 builtin_id가
         이미 있으면 손대지 않아서, 스마트팜/서울약사신협/동아DAPmall/
         대웅더샵을 generic 시절에 이미 등록해 쓰던 사용자는 v2.1~v2.6을
         아무리 새로 받아도 실제로는 계속 GenericCrawler로 동작하고
         있었음(로그인 정보를 넣어도 검색이 안 되거나 로그인이 겉보기로만
         성공하는 현상). 이제 저장된 crawler_type이 최신 preset과 다르면
         crawler_type/login_config/selectors/base_url만 최신값으로 갱신하고
         사용자의 크리덴셜·활성화 상태·이름은 그대로 유지하도록 수정.
  v2.6 — 스마트팜/서울약사신협 로그인 테스트 시 UnicodeDecodeError로 항상
         실패하던 버그 수정. 두 사이트 모두 EUC-KR 계열(cp949) 응답인데
         login() 안에서 encoding 지정 없이 text()를 호출해 UTF-8로 오판하고
         있었음 (search()는 이미 올바르게 처리 중이었음). 로그인 응답도 동일
         encoding으로 읽도록 수정.
  v2.5 — 내장 사이트 식별을 위한 builtin_id 필드 도입 (v2.1 작업 당시엔 4개
         사이트가 crawler_type("generic")을 공유해 즉시 문제가 됐고, 이후
         v2.2~v2.4에서 각자 전용 크롤러로 분리되며 crawler_type 충돌 자체는
         해소됐지만, name/crawler_type처럼 "사이트 관리 > 수정" 화면에서
         사용자가 바꿀 수 있는 값으로 내장 사이트를 식별하던 방식은 여전히
         취약함 — 이름이나 크롤러 유형을 바꾸면 다음 실행 때 내장 사이트가
         중복으로 다시 추가됨). 사용자가 편집할 수 없는 고정 식별자
         builtin_id를 추가해 load_config() 자동 복구, 구버전 config 마이그
         레이션, "데모 불러오기"의 로그인 정보 보존 로직 세 곳의 매칭 기준을
         모두 여기로 통일.
  v2.4 — 대웅더샵/동아DAPmall을 공유 GenericCrawler 대신 사이트별 전용 클래스
         (DaewoongTheShopCrawler/DapMallCrawler)로 분리. crawler_type을 각각
         daewoongtheshop/dapmall로 변경하고 CUSTOM_CRAWLERS에 등록. 이제 내장
         12개 사이트 전부 자기 자신만의 크롤러 클래스를 가짐. 대웅더샵의
         로그인/검색 URL·필드명은 v2.3에서 확인된 값을 그대로 사용하며, 검색
         결과 CSS 셀렉터와 동아DAPmall 전체는 여전히 미검증 placeholder.
  v2.3 — 대웅더샵(the.shop.co.kr / www.shop.co.kr) 로그인·검색 요청 형식 일부
         확인. 로그인 POST https://www.shop.co.kr/front/front/api/auth/login
         (필드 userId/userPwd, 페이로드가 JSON인지 form-urlencoded인지는 미확인),
         검색 GET https://the.shop.co.kr/contents/search?searchKey=all&
         searchVal={query} (Next.js SSR 풀 페이지 HTML에 상품 리스트가 직접
         렌더링됨을 확인). 단, 상품 목록 HTML의 정확한 CSS 셀렉터는 아직
         미확인이라 generic 크롤러 selectors는 여전히 placeholder임.
  v2.2 — 서울약사신협(cupharm.kr) 로그인/검색 스펙 확인(사용자 제공), 전용
         CupharmCrawler로 완성. 로그인 POST /member/login_chk.asp
         (w14_user_id/w14_user_pwd 폼 POST, "일치하지" 문자열로 실패 판별,
         "w14_user_cd" 포함 여부로 성공 판별), 검색 GET /order/order_goods.asp
         (s_c11_med_nm 등), 결과 행의 onclick="fun_old_list(...)" 파라미터에서
         단가/재고를 정규식으로 추출 (재고 0일 때 <td>가 숫자 대신 팝업
         아이콘으로 바뀌어 텍스트 파싱이 불안정하기 때문). 비밀번호 AES
         암호화 여부는 미확인 — 우선 평문 전송.
  v2.1 — 스마트팜(smartpharm.co.kr) 로그인/검색/상품목록 파싱 형식 확인, 전용
         SmartPharmCrawler로 완성. 로그인 POST /Login/Login.asp(UserID/UserPW
         평문, 암호화 없음), 검색 GET /Goods/Goods_List.asp(TopSearchKey는
         EUC-KR 인코딩 필수, TopSearch_CMP_NUM=0002 고정값), 목록 파싱은
         tr#GoodsTR 행에서 a.list(상품명)/td.smart_nomal(규격,제조사)/
         td.smart_money2(공급가)를 읽고 onclick 속성의 iPageGo(...Key=XXXX...)
         에서 상세 페이지 Key를 추출.
  v2.0 — 검색 결과 화면에 사이트별 결과 건수 표시 추가 (0건/오류인 사이트를
         검색할 때마다 바로 확인 가능 — 사이트 HTML 구조 변경으로 파싱이
         조용히 깨지는 문제를 사용자가 즉시 알아챌 수 있도록 함).
         바로팜 로그인 API 주소 변경(404) 및 팜스트리트 로그인 판정 로직
         (AJAX/JSON 응답 기준) 수정.
  v1.4 — 사이트 4곳 추가(대웅더샵/동아DAPmall/서울약사신협/스마트팜, generic 크롤러).
         샌드박스 네트워크 제한으로 실제 로그인/검색 응답을 확인하지 못해 로그인
         URL·필드명·검색 셀렉터는 placeholder임. "사이트 관리 > 수정"에서 실제
         값으로 보정 필요.
  v1.0 — 버전 넘버링 재시작 기준판. 8개 사이트(바로팜/유팜몰/한미몰/플랫팜/새로팜/
         팜뉴트리션/드시모네/팜스트리트) + 즐겨찾기/메모장/암호화 기능 포함.
         전체 디버그: Generic 크롤러 검색어 URL 인코딩 누락, 사이트 수정 시
         내장(builtin) 표시 소실, 미사용 import 제거.
"""

__version__ = "14.0"

# ═══════════════════════════════════════════════════════════════
# 표준 라이브러리
# ═══════════════════════════════════════════════════════════════
import json, re, sys, asyncio, time, random, base64, threading, webbrowser
from pathlib import Path
from datetime import datetime
from typing import Optional
from dataclasses import dataclass, field, asdict
from abc import ABC, abstractmethod
from urllib.parse import quote, urljoin, urlparse, parse_qs
from yarl import URL as YarlURL

import tkinter as tk
from tkinter import ttk, messagebox
import io

# ═══════════════════════════════════════════════════════════════
# 외부 패키지
# ═══════════════════════════════════════════════════════════════
try:
    import aiohttp
    from bs4 import BeautifulSoup
except ImportError:
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "aiohttp", "beautifulsoup4"])
    import aiohttp
    from bs4 import BeautifulSoup

# 결과창 썸네일용(선택) — 없으면 tk.PhotoImage로 PNG/GIF만 표시
try:
    from PIL import Image, ImageTk
except ImportError:
    Image = ImageTk = None


# ═══════════════════════════════════════════════════════════════
# 1. 비밀번호 암호화
# ═══════════════════════════════════════════════════════════════
class CredentialManager:
    KEY_FILE = Path.home() / ".wholesale_finder_key"

    def __init__(self):
        self._fernet = None
        try:
            from cryptography.fernet import Fernet
            key = self._load_or_create_key()
            self._fernet = Fernet(key)
            self.method = "AES (Fernet)"
        except ImportError:
            self.method = "Base64"

    def _load_or_create_key(self) -> bytes:
        from cryptography.fernet import Fernet
        if self.KEY_FILE.exists():
            return self.KEY_FILE.read_bytes().strip()
        key = Fernet.generate_key()
        self.KEY_FILE.write_bytes(key)
        try:
            self.KEY_FILE.chmod(0o600)
        except Exception:
            pass
        return key

    def encrypt(self, plain: str) -> str:
        if not plain:
            return ""
        if self._fernet:
            return "ENC:FERNET:" + self._fernet.encrypt(plain.encode()).decode()
        return "ENC:B64:" + base64.b64encode(plain.encode()).decode()

    def decrypt(self, cipher: str) -> str:
        if not cipher:
            return ""
        if not cipher.startswith("ENC:"):
            return cipher
        if cipher.startswith("ENC:FERNET:"):
            token = cipher[len("ENC:FERNET:"):]
            if self._fernet:
                return self._fernet.decrypt(token.encode()).decode()
            raise ValueError("cryptography 패키지 필요")
        if cipher.startswith("ENC:B64:"):
            return base64.b64decode(cipher[len("ENC:B64:"):]).decode()
        return cipher

    def mask(self, plain: str) -> str:
        if not plain:
            return ""
        return plain[:1] + "•" * min(len(plain) - 1, 8)

cred_mgr = CredentialManager()


# ═══════════════════════════════════════════════════════════════
# 2. 데이터 모델
# ═══════════════════════════════════════════════════════════════
@dataclass
class Product:
    name: str
    price: int
    unit_price: Optional[str]
    url: str
    site_name: str
    image_url: Optional[str] = None
    image_alts: list = field(default_factory=list)  # image_url 실패 시 시도할 주소 (v10.1)
    min_order_qty: Optional[int] = None
    shipping_fee: Optional[int] = None
    in_stock: bool = True
    extra_info: dict = field(default_factory=dict)

    @property
    def total_cost(self) -> int:
        return self.price + (self.shipping_fee or 0)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["total_cost"] = self.total_cost
        return d

@dataclass
class SearchResult:
    site_name: str
    query: str
    products: list
    searched_at: str = ""
    error: Optional[str] = None
    elapsed_sec: float = 0.0
    # 결과창 이미지용 (v9.0): 검색 세션 쿠키(Morsel 목록)와 첫 상품 원본(진단용)
    img_cookies: list = field(default_factory=list, repr=False)
    img_sample: str = field(default="", repr=False)
    fallback_query: str = ""  # 0건이라 대체 검색어로 찾은 경우 그 검색어 (v13.0)
    def __post_init__(self):
        if not self.searched_at:
            self.searched_at = datetime.now().isoformat()


# ═══════════════════════════════════════════════════════════════
# 3. 설정 관리
# ═══════════════════════════════════════════════════════════════
CONFIG_PATH = Path(__file__).parent / "config.json"
MEMO_PATH = Path(__file__).parent / "memo.dat"
DEBUG_DIR = Path(__file__).parent / "debug"

# 사이트별 상품명 검색 URL 패턴 (더블클릭/우클릭 검색용)
SITE_SEARCH_PATTERNS = {
    "바로팜":  "https://www.baropharm.com/order?q={query}",
    "유팜몰":  "https://www.upharmmall.co.kr/Search/Search.aspx?keyword={query}",
    "한미몰":  "https://www.hmpmall.co.kr/search/searchTwoStepList.do?productName={query}",
    "플랫팜":  "https://www.platpharm.co.kr/search?qs={query}",
    "새로팜":  "https://www.saeropharm.com/w/product/searchProductList.do?mainSchValue={query}",
    "광동몰":  "https://kdshop.co.kr/goods/category.do?stype=all&sword={query}",
    "서울약사신협": "https://www.cupharm.kr/order/order_goods.asp?s_c11_med_nm={query}&s_w11_ven_cd=13528&page=1&s_w12_flag=P&search_flg=ok&w14_user_type=1&search_type=2",
    "동성몰":  "https://www.dspmall.kr/goods/goods_search.php?keyword={query}",
    "팜페이몰": "https://www.pharmpaymall.com/",
    "선미약품": "http://sunmepharm.com/Service/Order/Order.asp?tx_physic={query}",
    "동화eMall": "https://www.dw1897.co.kr/emall/",
}

DEFAULT_CONFIG = {
    "version": __version__,
    "sites": [],  # 초기 실행 시 BUILTIN_SITES 자동 추가
    "favorites": [],
    "settings": {
        "max_results_per_site": 10,
        "timeout_seconds": 30,
        "sort_by": "price",
        "hide_soldout": False,
        "show_images": True,
    },
}

SITE_TEMPLATE = {
    "name": "", "enabled": True, "crawler_type": "generic",
    "base_url": "", "requires_login": False,
    "credentials": {"username": "", "password_encrypted": ""},
    "login_config": {
        "login_url": "/member/login", "login_method": "form_post",
        "login_fields": {"user_id": "{username}", "password": "{password}"},
        "csrf_selector": None, "csrf_field_name": None,
        "login_check_url": None, "login_check_selector": None, "login_check_text": None,
    },
    "selectors": {
        "search_url_pattern": "/search?q={query}",
        "product_list": ".product-item", "product_name": ".product-name",
        "product_price": ".product-price", "product_link": "a[href]", "product_image": "img",
    },
    "extra_config": {},
}

def load_config() -> dict:
    import copy
    if CONFIG_PATH.exists():
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            config = json.load(f)
        migrated = False
        for site in config.get("sites", []):
            creds = site.get("credentials", {})
            if "password" in creds and "password_encrypted" not in creds:
                plain = creds.pop("password")
                creds["password_encrypted"] = cred_mgr.encrypt(plain) if plain else ""
                migrated = True
            if "login_config" not in site:
                site["login_config"] = SITE_TEMPLATE["login_config"].copy()
                site["requires_login"] = bool(creds.get("username"))
                migrated = True
        # builtin_id가 없는 구버전 사이트는 이름으로 역보정
        # (builtin_id 도입 전 저장된 내장 사이트는 이름이 그대로일 것이므로 이름
        #  매칭이 안전함 — crawler_type은 여러 내장 사이트가 "generic"을 공유해
        #  단독으로는 신뢰 불가)
        builtin_id_by_name = {b["name"]: b["builtin_id"] for b in BUILTIN_SITES}
        for site in config.get("sites", []):
            if not site.get("builtin_id"):
                inferred = builtin_id_by_name.get(site.get("name"))
                if inferred:
                    site["builtin_id"] = inferred
                    migrated = True

        # 내장 사이트인데 crawler_type이 최신 preset과 다르면(예: generic 시절에
        # 저장된 뒤 나중에 전용 크롤러 클래스가 생긴 경우) 크롤러 구현 관련
        # 필드만 최신값으로 갱신한다. 이걸 안 하면 "누락된 사이트만 추가"하는
        # 아래 로직 때문에 builtin_id가 이미 있다는 이유로 영원히 generic에
        # 머무르게 됨 — 실제로 스마트팜/서울약사신협/동아DAPmall/대웅더샵이
        # 전용 크롤러로 업그레이드된 뒤에도 구버전 config에서 계속 generic으로
        # 동작하던 버그의 원인이었음. 크리덴셜/활성화 상태/이름은 그대로 유지.
        builtin_by_id = {b["builtin_id"]: b for b in BUILTIN_SITES}
        for site in config.get("sites", []):
            preset = builtin_by_id.get(site.get("builtin_id"))
            if preset and site.get("crawler_type") != preset["crawler_type"]:
                site["crawler_type"] = preset["crawler_type"]
                site["login_config"] = copy.deepcopy(preset["login_config"])
                site["selectors"] = copy.deepcopy(preset["selectors"])
                site["base_url"] = preset["base_url"]
                migrated = True

        # 내장 사이트가 빠져 있으면 자동 추가
        # (builtin_id 기준 매칭 — name은 사용자가 수정할 수 있고, crawler_type은
        #  여러 내장 사이트가 "generic"을 공유할 수 있어 단독으로는 신뢰 불가)
        existing_ids = {s.get("builtin_id") for s in config.get("sites", []) if s.get("builtin_id")}
        for builtin in BUILTIN_SITES:
            if builtin["builtin_id"] not in existing_ids:
                config.setdefault("sites", []).insert(0, copy.deepcopy(builtin))
                migrated = True
        if migrated:
            save_config(config)
        # favorites 키 없으면 추가 (구버전 호환)
        if "favorites" not in config:
            config["favorites"] = []
        return config
    # 최초 실행: 내장 사이트 포함된 기본 설정 생성
    config = json.loads(json.dumps(DEFAULT_CONFIG))
    config["sites"] = [copy.deepcopy(s) for s in BUILTIN_SITES]
    save_config(config)
    return config

def save_config(config: dict):
    config["version"] = __version__
    with open(CONFIG_PATH, "w", encoding="utf-8") as f:
        json.dump(config, f, ensure_ascii=False, indent=2)

def get_site_password(site: dict) -> str:
    enc = site.get("credentials", {}).get("password_encrypted", "")
    if not enc:
        return ""
    try:
        # v11.3: 붙여넣기 등으로 앞뒤 공백이 섞여 저장된 기존 비밀번호도 로그인되게 제거
        return cred_mgr.decrypt(enc).strip()
    except Exception:
        return ""


# v11.7: 한/영 키가 한글 상태에서 비밀번호를 입력하면 Tk 입력칸은 브라우저 비밀번호
# 칸과 달리 IME를 끄지 않아 "qwer"가 "ㅂㅈㄷㄱ"처럼 한글로 저장된다(● 표시라 안 보임).
# → 아이디는 맞는데 비밀번호만 틀리는 로그인 실패의 원인. 두벌식 자판 기준으로 되돌린다.
_KO_KEY = {
    "ㅂ": "q", "ㅈ": "w", "ㄷ": "e", "ㄱ": "r", "ㅅ": "t", "ㅛ": "y", "ㅕ": "u", "ㅑ": "i",
    "ㅐ": "o", "ㅔ": "p", "ㅁ": "a", "ㄴ": "s", "ㅇ": "d", "ㄹ": "f", "ㅎ": "g", "ㅗ": "h",
    "ㅓ": "j", "ㅏ": "k", "ㅣ": "l", "ㅋ": "z", "ㅌ": "x", "ㅊ": "c", "ㅍ": "v", "ㅠ": "b",
    "ㅜ": "n", "ㅡ": "m", "ㅃ": "Q", "ㅉ": "W", "ㄸ": "E", "ㄲ": "R", "ㅆ": "T", "ㅒ": "O",
    "ㅖ": "P", "ㅘ": "hk", "ㅙ": "ho", "ㅚ": "hl", "ㅝ": "nj", "ㅞ": "np", "ㅟ": "nl",
    "ㅢ": "ml", "ㄳ": "rt", "ㄵ": "sw", "ㄶ": "sg", "ㄺ": "fr", "ㄻ": "fa", "ㄼ": "fq",
    "ㄽ": "ft", "ㄾ": "fx", "ㄿ": "fv", "ㅀ": "fg", "ㅄ": "qt",
}
_KO_CHO = "ㄱㄲㄴㄷㄸㄹㅁㅂㅃㅅㅆㅇㅈㅉㅊㅋㅌㅍㅎ"
_KO_JUNG = "ㅏㅐㅑㅒㅓㅔㅕㅖㅗㅘㅙㅚㅛㅜㅝㅞㅟㅠㅡㅢㅣ"
_KO_JONG = ["", "ㄱ", "ㄲ", "ㄳ", "ㄴ", "ㄵ", "ㄶ", "ㄷ", "ㄹ", "ㄺ", "ㄻ", "ㄼ", "ㄽ", "ㄾ",
            "ㄿ", "ㅀ", "ㅁ", "ㅂ", "ㅄ", "ㅅ", "ㅆ", "ㅇ", "ㅈ", "ㅊ", "ㅋ", "ㅌ", "ㅍ", "ㅎ"]


def has_hangul(text: str) -> bool:
    return any("\u3131" <= ch <= "\u318e" or "\uac00" <= ch <= "\ud7a3" for ch in text or "")


def hangul_to_qwerty(text: str) -> str:
    """한글 자판 상태로 친 글자를 영문 자판 키로 되돌림 (예: "ㅂㅈㄷㄱ1234" → "qwer1234")."""
    out = []
    for ch in text:
        code = ord(ch) - 0xAC00
        if 0 <= code < 11172:
            cho, rest = divmod(code, 588)
            jung, jong = divmod(rest, 28)
            for jamo in (_KO_CHO[cho], _KO_JUNG[jung], _KO_JONG[jong]):
                out.append(_KO_KEY.get(jamo, jamo))
        else:
            out.append(_KO_KEY.get(ch, ch))
    return "".join(out)


def confirm_password_input(pw: str, parent) -> Optional[str]:
    """저장 직전 비밀번호 확인. 한글이 섞였으면 영문 변환 여부를 묻는다.
    반환: 저장할 비밀번호, 저장 취소면 None."""
    if not has_hangul(pw):
        return pw
    fixed = hangul_to_qwerty(pw)
    ans = messagebox.askyesnocancel(
        "비밀번호 확인",
        "비밀번호에 한글이 들어 있습니다.\n"
        "한/영 키가 한글 상태에서 입력된 것 같습니다.\n\n"
        f"영문 자판 기준으로 바꾸면: {fixed}\n\n"
        "예: 바꿔서 저장   아니오: 입력한 그대로 저장   취소: 다시 입력",
        parent=parent)
    if ans is None:
        return None
    return fixed if ans else pw


def login_failure_hint(site: dict) -> str:
    """로그인 실패 시 덧붙일 진단 문구 (v11.7)."""
    pw = get_site_password(site)
    if pw and has_hangul(pw):
        return ("\n   → 저장된 비밀번호에 한글이 섞여 있습니다(한/영 키 상태). "
                "'🔑 로그인 설정'에서 영문으로 다시 입력하세요.")
    return ""


def password_missing_message(site: dict, site_name: str) -> str:
    """비밀번호를 못 얻었을 때의 오류 문구 (v11.3).

    저장된 값이 있는데도 못 푸는 경우(다른 PC의 config.json을 옮겨 왔거나
    ~/.wholesale_finder_key 키 파일이 바뀐 경우)를 "미설정"과 구분해 알려 준다.
    """
    enc = site.get("credentials", {}).get("password_encrypted", "")
    if enc:
        return (f"'{site_name}' 저장된 비밀번호를 읽을 수 없습니다 "
                f"(다른 PC에서 옮긴 설정이거나 암호화 키 파일이 바뀜). "
                f"사이트 설정에서 비밀번호를 다시 입력하세요.")
    return f"'{site_name}' 비밀번호 미설정"


# ── 계정 목록 내보내기/가져오기 (v12.0) ──
# 파일 형식(JSON): {"format": "WPF-CRED", "v": 1, "kdf": "scrypt", "n","r","p",
#   "salt", "nonce", "data"(base64)} — data = AES-256-GCM(scrypt(암호, salt), 계정 JSON)
# 계정 JSON: {"exported_at", "app_version", "accounts": [{"builtin_id", "name", "base_url",
#   "username", "password", "site"(사용자 추가 사이트만 — 비밀번호 뺀 사이트 설정)}]}
CRED_EXPORT_FORMAT = "WPF-CRED"
CRED_EXPORT_EXT = ".wpfcred"
_SCRYPT_N, _SCRYPT_R, _SCRYPT_P = 2 ** 15, 8, 1


class CredentialTransferError(Exception):
    pass


def _transfer_crypto():
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
        from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
        from cryptography.exceptions import InvalidTag
    except ImportError:
        raise CredentialTransferError(
            "cryptography 패키지가 필요합니다.\n명령 프롬프트에서: pip install cryptography")
    return AESGCM, Scrypt, InvalidTag


def _derive_transfer_key(passphrase: str, salt: bytes, n: int, r: int, p: int) -> bytes:
    _, Scrypt, _ = _transfer_crypto()
    return Scrypt(salt=salt, length=32, n=n, r=r, p=p).derive(passphrase.encode("utf-8"))


def collect_export_accounts(config: dict) -> list:
    """아이디가 저장된 사이트의 계정(평문 비밀번호 포함) 목록."""
    import copy
    accounts = []
    for site in config.get("sites", []):
        creds = site.get("credentials", {})
        username = creds.get("username", "")
        if not username:
            continue
        acc = {
            "builtin_id": site.get("builtin_id", ""),
            "name": site.get("name", ""),
            "base_url": site.get("base_url", ""),
            "username": username,
            "password": get_site_password(site),
        }
        if not site.get("builtin_id"):
            s = copy.deepcopy(site)
            s["credentials"] = {"username": "", "password_encrypted": ""}
            acc["site"] = s
        accounts.append(acc)
    return accounts


def encrypt_accounts(accounts: list, passphrase: str) -> bytes:
    import os
    AESGCM, _, _ = _transfer_crypto()
    salt, nonce = os.urandom(16), os.urandom(12)
    key = _derive_transfer_key(passphrase, salt, _SCRYPT_N, _SCRYPT_R, _SCRYPT_P)
    plain = json.dumps({"exported_at": datetime.now().isoformat(timespec="seconds"),
                        "app_version": __version__, "accounts": accounts},
                       ensure_ascii=False).encode("utf-8")
    aad = CRED_EXPORT_FORMAT.encode()
    ct = AESGCM(key).encrypt(nonce, plain, aad)
    b64 = lambda b: base64.b64encode(b).decode()
    return json.dumps({"format": CRED_EXPORT_FORMAT, "v": 1, "kdf": "scrypt",
                       "n": _SCRYPT_N, "r": _SCRYPT_R, "p": _SCRYPT_P,
                       "salt": b64(salt), "nonce": b64(nonce), "data": b64(ct)},
                      indent=1).encode("utf-8")


def decrypt_accounts(blob: bytes, passphrase: str) -> dict:
    AESGCM, _, InvalidTag = _transfer_crypto()
    try:
        env = json.loads(blob.decode("utf-8"))
        if env.get("format") != CRED_EXPORT_FORMAT:
            raise ValueError
        n, r, p = int(env["n"]), int(env["r"]), int(env["p"])
        if not (2 ** 10 <= n <= 2 ** 20 and 1 <= r <= 32 and 1 <= p <= 16):
            raise ValueError
        salt = base64.b64decode(env["salt"])
        nonce = base64.b64decode(env["nonce"])
        ct = base64.b64decode(env["data"])
    except Exception:
        raise CredentialTransferError("계정 내보내기 파일이 아니거나 파일이 손상되었습니다.")
    key = _derive_transfer_key(passphrase, salt, n, r, p)
    try:
        plain = AESGCM(key).decrypt(nonce, ct, CRED_EXPORT_FORMAT.encode())
    except InvalidTag:
        raise CredentialTransferError("암호가 틀렸습니다. (또는 파일이 손상됨)")
    data = json.loads(plain.decode("utf-8"))
    if not isinstance(data.get("accounts"), list):
        raise CredentialTransferError("파일 내용이 올바르지 않습니다.")
    return data


def _match_site(config: dict, acc: dict) -> Optional[dict]:
    sites = config.get("sites", [])
    if acc.get("builtin_id"):
        for s in sites:
            if s.get("builtin_id") == acc["builtin_id"]:
                return s
    for s in sites:
        if s.get("name") == acc.get("name") and not (s.get("builtin_id") and acc.get("builtin_id")):
            return s
    return None


def plan_import(config: dict, accounts: list) -> dict:
    """가져오기 분류: new(계정 없는 기존 사이트), same(이미 동일), conflict(다른 계정 있음),
    add_site(이 PC에 없는 사용자 사이트), missing(매칭 불가)."""
    plan = {"new": [], "same": [], "conflict": [], "add_site": [], "missing": []}
    for acc in accounts:
        if not acc.get("username"):
            continue
        site = _match_site(config, acc)
        if site is None:
            plan["add_site" if acc.get("site") else "missing"].append((None, acc))
            continue
        cur_user = site.get("credentials", {}).get("username", "")
        cur_pw = get_site_password(site)
        if not cur_user and not site.get("credentials", {}).get("password_encrypted"):
            plan["new"].append((site, acc))
        elif cur_user == acc["username"] and cur_pw == (acc.get("password") or "").strip():
            plan["same"].append((site, acc))
        else:
            plan["conflict"].append((site, acc))
    return plan


def apply_import(config: dict, plan: dict, overwrite: bool) -> int:
    """계획대로 config에 반영(이 PC 키로 다시 암호화). 반영한 계정 수 반환."""
    import copy
    def put(site, acc):
        creds = site.setdefault("credentials", {})
        creds["username"] = acc["username"]
        pw = (acc.get("password") or "").strip()
        creds["password_encrypted"] = cred_mgr.encrypt(pw) if pw else ""
        site["requires_login"] = True
    count = 0
    targets = plan["new"] + (plan["conflict"] if overwrite else [])
    for site, acc in targets:
        put(site, acc)
        count += 1
    for _, acc in plan["add_site"]:
        site = copy.deepcopy(acc["site"])
        site.pop("builtin_id", None)
        site.pop("builtin", None)
        put(site, acc)
        config.setdefault("sites", []).append(site)
        count += 1
    return count


# ═══════════════════════════════════════════════════════════════
# 4. 크롤러
# ═══════════════════════════════════════════════════════════════
class LoginError(Exception):
    pass

# encodeURIComponent()가 인코딩하지 않는 문자 집합 (영숫자와 -_.~ 는 quote 기본값)
DWR_SAFE = "!*'()"

def _make_cookie_jar():
    """브라우저처럼 쿠키 값을 따옴표 없이 보내는 쿠키 저장소 (v4.2).
    aiohttp 기본값(quote_cookie=True)은 값에 '='가 있으면 JSESSIONID="...="처럼
    큰따옴표로 감싸 보냄. 팜스트리트 서버는 이를 다른 세션 ID로 보고 요청마다
    새 세션을 발급해, 로그인 직후 다음 요청부터 비로그인 상태가 됐음(실서버에서
    따옴표 유무만 바꿔 비교해 확인). 브라우저는 항상 원본 그대로 보내므로 전
    사이트 공통으로 적용."""
    try:
        return aiohttp.CookieJar(unsafe=True, quote_cookie=False)
    except TypeError:  # aiohttp 3.8 미만
        return aiohttp.CookieJar(unsafe=True)


class BaseCrawler(ABC):
    def __init__(self, site_config: dict):
        self.config = site_config
        self.base_url = site_config.get("base_url", "").rstrip("/")
        self.credentials = site_config.get("credentials", {})
        self.login_config = site_config.get("login_config", {})
        self.selectors = site_config.get("selectors", {})
        self.site_name = site_config.get("name", "Unknown")
        self.session: Optional[aiohttp.ClientSession] = None
        self.logged_in = False
        self._csrf_token = None
        self.img_sample = ""  # 첫 상품 원본 HTML/JSON — 이미지 진단 파일용 (v9.0)
        self._headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/125.0.0.0 Safari/537.36",
            "Accept-Language": "ko-KR,ko;q=0.9",
        }

    async def _ensure_session(self):
        if self.session is None or self.session.closed:
            self.session = aiohttp.ClientSession(
                headers=self._headers,
                cookie_jar=_make_cookie_jar(),
                timeout=aiohttp.ClientTimeout(total=30),
            )

    async def close(self):
        if self.session and not self.session.closed:
            await self.session.close()

    async def get_html(self, url):
        await self._ensure_session()
        async with self.session.get(url) as r:
            r.raise_for_status(); return await r.text()

    async def get_soup(self, url):
        return BeautifulSoup(await self.get_html(url), "html.parser")

    async def post_form(self, url, data):
        await self._ensure_session()
        async with self.session.post(url, data=data) as r:
            await r.text(); return r

    async def _fetch_csrf(self):
        sel = self.login_config.get("csrf_selector")
        if not sel: return None
        soup = await self.get_soup(self.full_url(self.login_config.get("login_url", "")))
        el = soup.select_one(sel)
        if el: self._csrf_token = el.get("value", "")
        return self._csrf_token

    async def login(self):
        username = self.credentials.get("username", "")
        if not username: return
        password = get_site_password(self.config)
        if not password:
            raise LoginError(password_missing_message(self.config, self.site_name))
        await self._fetch_csrf()
        login_url = self.full_url(self.login_config.get("login_url", "/member/login"))
        fields = self.login_config.get("login_fields", {})
        data = {k: v.replace("{username}", username).replace("{password}", password) for k, v in fields.items()}
        csrf_field = self.login_config.get("csrf_field_name")
        if csrf_field and self._csrf_token:
            data[csrf_field] = self._csrf_token
        await self.post_form(login_url, data)
        if not await self.verify_login():
            raise LoginError(f"'{self.site_name}' 로그인 실패")
        self.logged_in = True

    async def verify_login(self) -> bool:
        cu = self.login_config.get("login_check_url")
        if cu:
            try:
                html = await self.get_html(self.full_url(cu))
                cs = self.login_config.get("login_check_selector")
                if cs: return BeautifulSoup(html, "html.parser").select_one(cs) is not None
                ct = self.login_config.get("login_check_text")
                if ct: return ct in html
                return True
            except: return False
        await self._ensure_session()
        return len(self.session.cookie_jar.filter_cookies(YarlURL(self.base_url))) > 0

    @staticmethod
    def extract_price(text):
        if not text: return 0
        c = re.sub(r"[^\d]", "", text)
        return int(c) if c else 0

    @staticmethod
    def clean_text(text):
        return re.sub(r"\s+", " ", text).strip() if text else ""

    SOLDOUT_RE = re.compile(r"품절(?!\s*임박)|일시\s*품절|재고\s*없음|매진|sold\s*-?\s*out|out\s+of\s+stock",
                            re.IGNORECASE)

    @classmethod
    def stock_in(cls, v, default: bool = True) -> bool:
        """재고 값 → 재고 있음 여부 (v11.4).
        숫자 0·"0"·"0.00"·"0개"·"1,200"·-3 등 형식에 상관없이 0 이하이면 품절.
        "품절"/"없음" 등 문자열도 품절. 값이 없거나(None·"") 해석 불가하면 default."""
        if v is None or isinstance(v, bool):
            return default if v is None else v
        if isinstance(v, (int, float)):
            return v > 0
        t = str(v).strip()
        if not t:
            return default
        if cls.SOLDOUT_RE.search(t):
            return False
        m = re.search(r"-?\d+(?:\.\d+)?", t.replace(",", ""))
        if m:
            return float(m.group()) > 0
        return default

    @classmethod
    def soldout_mark(cls, el) -> bool:
        """상품 HTML 요소에 품절 표시(문구·soldout 클래스·alt="품절" 아이콘)가 있는지 (v11.4).
        재고 수량을 주지 않는 사이트의 보조 판정용. "품절임박"은 제외."""
        if el is None:
            return False
        try:
            if cls.SOLDOUT_RE.search(el.get_text(" ")):
                return True
            for t in [el] + el.find_all(True):
                cl = " ".join(t.get("class") or []).lower()
                if "soldout" in cl or "sold_out" in cl or "sold-out" in cl:
                    return True
                alt = (t.get("alt") or "") + " " + (t.get("title") or "")
                src = (t.get("src") or "").lower() if t.name == "img" else ""
                if (alt.strip() and cls.SOLDOUT_RE.search(alt)) or "soldout" in src or "sold_out" in src:
                    return True
        except Exception:
            return False
        return False

    @staticmethod
    def extract_alert(html):
        m = re.search(r"""alert\(\s*(["'])(.*?)\1\s*\)""", html or "", re.S)
        if not m:
            return None
        return re.sub(r"\s+", " ", m.group(2).replace("\\n", " ")).strip()

    @staticmethod
    def extract_js_redirect(html):
        m = re.search(r"""location\.(?:replace\(|href\s*=)\s*(["'])(.*?)\1""", html or "")
        return m.group(2) if m else None

    def save_debug(self, stage: str, text: str, ext: str = "html") -> str:
        """사이트 응답을 debug 폴더에 저장하고 경로를 반환 (구조 분석용, v4.0).
        실계정으로만 보이는 페이지(로그인 후 검색 결과 등)를 사용자가 그대로
        전달해 분석할 수 있게 하기 위함. 실패해도 검색 자체엔 영향 없음."""
        try:
            DEBUG_DIR.mkdir(exist_ok=True)
            safe = re.sub(r"[^\w가-힣-]", "_", f"{self.site_name}_{stage}")
            path = DEBUG_DIR / f"{safe}_{datetime.now():%Y%m%d_%H%M%S}.{ext}"
            path.write_text(text or "", encoding="utf-8")
            return str(path)
        except Exception:
            return "(저장 실패)"

    # ── 상품 이미지 (v9.0) ──
    # lazy-load 사이트는 src에 더미(data URI·로딩 gif)를 두고 실제 주소를 아래 속성에 둠
    LAZY_IMG_ATTRS = ("data-original", "data-src", "ec-data-src", "data-lazy-src", "data-lazy", "src")
    PLACEHOLDER_IMG_RE = re.compile(
        r"(^data:|blank\.|spacer\.|img_loading|ajax_loader|/no_?\d+\.gif|no_?image|noimg|1x1\.)", re.I)

    @classmethod
    def pick_img_src(cls, img_el) -> str:
        """img 태그에서 실제 이미지 주소(상대 주소 그대로)를 고름. 더미/플레이스홀더면 ""."""
        if img_el is None:
            return ""
        for attr in cls.LAZY_IMG_ATTRS:
            v = (img_el.get(attr) or "").strip()
            if v and not cls.PLACEHOLDER_IMG_RE.search(v):
                return v
        return ""

    @classmethod
    def abs_img_url(cls, src, page_url: str) -> Optional[str]:
        """이미지 주소를 절대 주소로. "//host/a.jpg"·"/a.jpg"·"../a.jpg" 모두 처리.
        (v8까지 일부 크롤러가 "/"로 시작하면 사이트 주소를 그냥 붙여 "//host/..."를
        "https://사이트//host/..."로 깨뜨렸음 — 팜스트리트 실측: 깨진 주소 302 HTML)"""
        src = (src or "").strip()
        if not src or cls.PLACEHOLDER_IMG_RE.search(src) or src.endswith("/"):
            return None
        if src.startswith("//"):
            return "https:" + src
        return urljoin(page_url, src)

    ICON_IMG_RE = re.compile(r"(icon|ico_|btn|bullet|arrow|badge)[^/]*$", re.I)

    @classmethod
    def first_img_url(cls, el, page_url: str) -> Optional[str]:
        """요소 안 img 중 아이콘·버튼·더미를 건너뛴 첫 상품 이미지의 절대 주소"""
        for img_el in el.select("img"):
            src = cls.pick_img_src(img_el)
            if src and not cls.ICON_IMG_RE.search(src.split("?")[0]):
                url = cls.abs_img_url(src, page_url)
                if url:
                    return url
        return None

    def note_img_sample(self, raw, missing: bool = False):
        """상품 원본을 기억 — 이미지가 안 보일 때 진단 파일에 넣어 구조 확인용.
        이미지 주소가 없는 상품(missing=True)의 원본을 우선 남김 (v10.0)"""
        if raw is None or getattr(self, "_img_sample_missing", False):
            return
        if missing or not self.img_sample:
            self.img_sample = (raw if isinstance(raw, str) else json.dumps(raw, ensure_ascii=False))[:4000]
            self._img_sample_missing = missing

    def full_url(self, path):
        if not path: return self.base_url
        if path.startswith("http"): return path
        return f"{self.base_url}/{path.lstrip('/')}"

    @abstractmethod
    async def search(self, query, max_results=10) -> list: ...


class GenericCrawler(BaseCrawler):
    async def search(self, query, max_results=10):
        pat = self.selectors.get("search_url_pattern", "/search?q={query}")
        soup = await self.get_soup(self.full_url(pat.replace("{query}", quote(query))))
        sel = self.selectors
        products = []
        for item in soup.select(sel.get("product_list", ".product-item"))[:max_results]:
            try:
                ne = item.select_one(sel.get("product_name", ".product-name"))
                pe = item.select_one(sel.get("product_price", ".product-price"))
                le = item.select_one(sel.get("product_link", "a[href]"))
                if not (ne and pe): continue
                products.append(Product(
                    name=self.clean_text(ne.get_text()), price=self.extract_price(pe.get_text()),
                    unit_price=None, url=self.full_url(le["href"]) if le else "",
                    site_name=self.site_name,
                ))
            except: continue
        products.sort(key=lambda p: p.price)
        return products


class DemoCrawler(BaseCrawler):
    DEMO_DB = {
        "장갑": [("니트릴 장갑 100매 (M)", 8500, 15200, "100매당 8,500원"), ("라텍스 장갑 100매 (L)", 7200, 13800, "100매당 7,200원"),
                ("비닐 장갑 500매", 4500, 8900, "100매당 900원"), ("면 장갑 10켤레", 3200, 6500, "1켤레당 320원")],
        "마스크": [("KF94 마스크 50매", 15000, 28000, "1매당 300원"), ("KF80 마스크 100매", 12000, 22000, "1매당 120원"),
                 ("덴탈 마스크 200매", 9800, 18500, "1매당 49원"), ("3중 필터 마스크 50매", 6500, 12000, "1매당 130원")],
        "소독제": [("에탄올 소독제 4L", 18000, 32000, "1L당 4,500원"), ("손 소독제 500ml x 12", 24000, 42000, "1개당 2,000원"),
                 ("살균 소독 티슈 100매 x 10", 15500, 28000, "1매당 15.5원"), ("차아염소산 소독수 20L", 22000, 38000, "1L당 1,100원")],
    }
    async def login(self): self.logged_in = True
    async def verify_login(self): return True
    async def search(self, query, max_results=10):
        matched = next((v for k, v in self.DEMO_DB.items() if k in query), None)
        if not matched: matched = [("일반 상품 A", 5000, 9500, None), ("일반 상품 B", 8000, 15000, None)]
        products = []
        for name, lo, hi, up in matched[:max_results]:
            products.append(Product(name=name, price=random.randint(lo, hi), unit_price=up,
                url=f"{self.base_url}/product/{random.randint(10000,99999)}", site_name=self.site_name,
                shipping_fee=random.choice([0, 0, 2500, 3000]), in_stock=random.random() > 0.1,
                min_order_qty=random.choice([None, 1, 5, 10])))
        products.sort(key=lambda p: p.price)
        return products

class BaroPharmCrawler(BaseCrawler):
    """
    바로팜 (baropharm.com) 전용 크롤러.

    로그인: POST https://api-v2.baropharm.com/auth/login (2026-09 확인, 구 주소는 404)
            payload: {"username": "...", "password": "..."}
            응답: {"key": "토큰값"} → 이후 요청에 Authorization: Token <key> 헤더

    검색:   GET https://api-v2.baropharm.com/me/search/products?q=검색어
            응답: {"products": [{"name": "...", "items": [{"lowest_price": ..., ...}]}]}
    """

    API_LOGIN   = "https://api-v2.baropharm.com/auth/login"
    API_SEARCH  = "https://api-v2.baropharm.com/me/search/products"
    WEB_PRODUCT = "https://www.baropharm.com/order?q="

    def __init__(self, site_config: dict):
        super().__init__(site_config)
        self._token = None

    async def login(self):
        username = self.credentials.get("username", "")
        if not username:
            return
        password = get_site_password(self.config)
        if not password:
            raise LoginError(password_missing_message(self.config, self.site_name))

        await self._ensure_session()
        async with self.session.post(
            self.API_LOGIN,
            json={"username": username, "password": password},
            headers={**self._headers, "Content-Type": "application/json"},
        ) as resp:
            if resp.status != 200:
                body = await resp.text()
                raise LoginError(
                    f"'{self.site_name}' 로그인 실패 (HTTP {resp.status}): {body[:200]}"
                )
            data = await resp.json(content_type=None)
            self._token = data.get("key") or data.get("token")

        if not self._token:
            raise LoginError(f"'{self.site_name}' 로그인 응답에 토큰이 없습니다.")
        self.logged_in = True

    async def verify_login(self) -> bool:
        return bool(self._token)

    async def search(self, query: str, max_results: int = 10) -> list:
        if not self._token:
            raise LoginError(f"'{self.site_name}' 로그인이 필요합니다.")

        await self._ensure_session()
        headers = {
            **self._headers,
            "Authorization": f"Token {self._token}",
            "Accept": "application/json",
        }

        url = f"{self.API_SEARCH}?q={quote(query)}"

        async with self.session.get(url, headers=headers) as resp:
            if resp.status == 401:
                raise LoginError(f"'{self.site_name}' 인증 만료. 다시 로그인하세요.")
            resp.raise_for_status()
            data = await resp.json(content_type=None)

        products = []
        for group in data.get("products") or []:
            # API가 값이 없는 필드를 키 누락이 아니라 null로 주므로 .get(k, 기본값)이 안 먹힘
            group_name = group.get("name") or ""
            manufacturer = group.get("manufacturer") or ""
            thumbnail = group.get("thumbnail") or ""

            for item in group.get("items") or []:
                try:
                    # 가격: lowest_price가 실제 판매가 (확인됨)
                    price = item.get("lowest_price") or 0

                    # 상품명 구성: name + standard + unit_count + dosage_form
                    name = item.get("name") or group_name
                    standard = str(item.get("standard") or "").strip()
                    unit_count = item.get("unit_count")
                    dosage_form = item.get("dosage_form") or ""

                    unit_str = f"{unit_count}{dosage_form}" if unit_count and dosage_form else ""
                    spec = f"{standard} {unit_str}".strip() if standard else unit_str

                    if spec:
                        name = f"{name} {spec}"

                    categories = item.get("categories") or []
                    cat_str = "/".join(str(c.get("name", "") if isinstance(c, dict) else c) for c in categories)
                    wholesalers_count = item.get("wholesalers_count", 0)
                    discount_rate = item.get("discount_rate") or item.get("max_discount_rate") or 0

                    extra = {}
                    if manufacturer:
                        extra["제조사"] = manufacturer
                    if cat_str:
                        extra["카테고리"] = cat_str
                    if discount_rate:
                        extra["할인율"] = f"{discount_rate}%"
                    if wholesalers_count:
                        extra["도매처 수"] = wholesalers_count

                    img = (item.get("images") or [None])[0] or thumbnail
                    self.note_img_sample({"group": {k: v for k, v in group.items() if k != "items"},
                                          "item": item}, missing=not img)
                    products.append(Product(
                        name=name,
                        price=price,
                        unit_price=unit_str if unit_str else None,
                        url=f"{self.WEB_PRODUCT}{quote(query)}",
                        site_name=self.site_name,
                        image_url=img,
                        in_stock=self.stock_in(item.get("total_qty"), default=False),
                        extra_info=extra,
                    ))
                except Exception:
                    continue

        products.sort(key=lambda p: p.price if p.price > 0 else 999999999)
        return products[:max_results]


class UPharmMallCrawler(BaseCrawler):
    """
    유팜몰 (upharmmall.co.kr) 전용 크롤러.

    로그인 (재확인됨, DevTools 캡처): 메인 페이지(default.aspx)에서 __VIEWSTATE
    추출 후 같은 URL로 클래식 ASP.NET WebForms 풀 포스트백.
      - 필드: winClosed/errorMessage/informationMessage/confirmMessage/
        __EVENTTARGET/__EVENTARGUMENT/__VIEWSTATE/__VIEWSTATEGENERATOR/
        ctl00$HeaderControl$txtTopUserID/txtTopPwd/hidPwd/hidSaveidCheck(체크
        안하면 "0")/ibtnTopLogin/hidUpPw/hidPwRetn/data/gubun/topMaker/
        topKeyword/hiTopWidth/hiTopHeight. ex_chk(아이디 저장 체크박스)는
        미체크 시 폼에서 아예 전송 안 됨.
      - ⚠️ 로그인 성공 판정 주의: 응답 HTML에 "mypage"/"logout" 문자열은
        비로그인 상태에도 항상 포함되어 있음(정적 "/Mypage/..." 링크들,
        Logout() 함수의 "/Member/LogOut.aspx" 참조) — 이 기준으로 판정하면
        로그인 실패해도 항상 성공으로 오판해 실제로는 비로그인 세션으로
        검색이 진행되고 결과가 조용히 0건이 됨.
      - ⚠️ `var isLogin = "true"/"false";` 도 신뢰할 수 없음(v3.0에서 이 값으로
        판정하도록 고쳤으나 틀린 전제였음) — 사용자가 실제 정상 계정으로 재현해
        확인한 결과, 이 값은 페이지 소스에 그냥 "false"로 고정 박혀있는
        placeholder이고 실제 로그인 여부와 무관함. 로그인 성공/실패는 클라이언트
        스크립트 리다이렉트로 구분됨을 DevTools 캡처로 확인:
        - 성공 시 응답 맨 앞에 `<script>location.href='/?type=2'</script>`가
          포함되고, 브라우저는 이 스크립트를 실행해 `/?type=2`로 이동(정상
          로그인된 메인 화면).
        - 실패 시 이 리다이렉트가 없고 대신 `alert('회원 정보가 일치하지
          않습니다. 다시 시도해 주시기 바랍니다.')` 류의 경고가 뜸.
        따라서 `location.href='/?type=2'` 리다이렉트 스크립트 존재 여부로
        판정해야 함.

    검색 흐름 (확인됨): /Search/Search.aspx?keyword={query}(UTF-8 인코딩) → HTML 파싱
      - #tbodyProdList tr[data-idx]: 상품 행(상품코드 포함). ⚠️ 우측 공급사별
        가격 패널(#tbodyVendorList)도 tr에 data-idx를 쓰므로 컨테이너로
        범위를 좁혀야 함(그러지 않아도 span 미존재로 걸러지긴 하지만 더 명확).
      - span[id*="lblProductName"]: 상품명
      - span[id*="lblPrice"]: 가격 (예: "2,600원")
      - span[id*="lblStandard"]: 규격/제조사 (예: "200매*1EA / 한진양행")
    """

    LOGIN_URL  = "https://www.upharmmall.co.kr/"
    SEARCH_URL = "https://www.upharmmall.co.kr/Search/Search.aspx"

    async def login(self):
        username = self.credentials.get("username", "")
        if not username:
            return
        password = get_site_password(self.config)
        if not password:
            raise LoginError(password_missing_message(self.config, self.site_name))

        await self._ensure_session()

        # 1) 메인 페이지에서 __VIEWSTATE 추출
        async with self.session.get(self.LOGIN_URL, headers=self._headers) as resp:
            html = await resp.text()
        soup = BeautifulSoup(html, "html.parser")

        viewstate = ""
        vs_el = soup.find("input", {"name": "__VIEWSTATE"})
        if vs_el:
            viewstate = vs_el.get("value", "")

        vsg = ""
        vsg_el = soup.find("input", {"name": "__VIEWSTATEGENERATOR"})
        if vsg_el:
            vsg = vsg_el.get("value", "")

        # 2) ASP.NET 폼 POST 로그인
        login_data = {
            "winClosed": "open",
            "errorMessage": "",
            "informationMessage": "",
            "confirmMessage": "",
            "__EVENTTARGET": "",
            "__EVENTARGUMENT": "",
            "__VIEWSTATE": viewstate,
            "__VIEWSTATEGENERATOR": vsg,
            "ctl00$HeaderControl$txtTopUserID": username,
            "ctl00$HeaderControl$txtTopPwd": password,
            "ctl00$HeaderControl$hidPwd": "",
            "ctl00$HeaderControl$hidSaveidCheck": "0",
            "ctl00$HeaderControl$ibtnTopLogin": "로그인",
            "ctl00$HeaderControl$hidUpPw": "N",
            "ctl00$HeaderControl$hidPwRetn": "",
            "data": "",
            "gubun": "",
            "topMaker": "",
            "topKeyword": "",
            "ctl00$HeaderControl$hiTopWidth": "1920",
            "ctl00$HeaderControl$hiTopHeight": "1080",
        }

        async with self.session.post(
            self.LOGIN_URL, data=login_data, headers={
                **self._headers,
                "Content-Type": "application/x-www-form-urlencoded",
                "Referer": self.LOGIN_URL,
                "Origin": "https://www.upharmmall.co.kr",
            }
        ) as resp:
            result_html = await resp.text()

        # ⚠️ "mypage"/"logout" 문자열, `var isLogin = "true"/"false"` 모두
        # 신뢰 불가(둘 다 비로그인 상태에도 그대로 나타남 — docstring 참고).
        # 실제 로그인 성공 시에만 응답 맨 앞에 포함되는 `location.href='/?type=2'`
        # 리다이렉트 스크립트로 판정 (사용자가 성공/실패 두 경우 모두 실제
        # DevTools 캡처로 확인함).
        login_ok = re.search(r"location\.href\s*=\s*['\"]\/\?type=2['\"]", result_html) is not None
        if login_ok:
            self.logged_in = True
        else:
            raise LoginError(f"'{self.site_name}' 로그인 실패 — ID/비밀번호를 확인하세요.")

    async def verify_login(self) -> bool:
        return self.logged_in

    async def search(self, query: str, max_results: int = 10) -> list:
        await self._ensure_session()

        # 검색 HTML 가져오기
        search_url = f"{self.SEARCH_URL}?keyword={quote(query)}"
        async with self.session.get(search_url, headers={
            **self._headers, "Referer": self.LOGIN_URL,
        }) as resp:
            html = await resp.text()

        soup = BeautifulSoup(html, "html.parser")
        products = []

        # 상품 행: #tbodyProdList 안의 <tr data-idx="3G8000005-060"> (확인됨)
        # ⚠️ 우측 공급사별 가격 패널(#tbodyVendorList)도 tr에 data-idx를 써서
        # 컨테이너로 범위를 좁혀야 함 — 안 좁혀도 span 미존재로 걸러지긴 함
        rows = soup.select('#tbodyProdList tr[data-idx]')

        for row in rows:
            try:
                prod_code = row.get("data-idx", "")

                # 상품명: span[id*="lblProductName"]
                name_el = row.select_one('span[id*="lblProductName"]')
                name = self.clean_text(name_el.get_text()) if name_el else ""
                if not name:
                    continue

                # 가격: span[id*="lblPrice"] → "3,500원"
                price = 0
                price_el = row.select_one('span[id*="lblPrice"]')
                if price_el:
                    price = self.extract_price(price_el.get_text())

                # 규격/제조사: span[id*="lblStandard"] → "50매입 / (주)대성메디케어"
                spec = ""
                maker = ""
                std_el = row.select_one('span[id*="lblStandard"]')
                if std_el:
                    std_text = self.clean_text(std_el.get_text())
                    if " / " in std_text:
                        parts = std_text.split(" / ", 1)
                        spec = parts[0].strip()
                        maker = parts[1].strip()
                    else:
                        spec = std_text

                # 이미지
                img_el = row.select_one('img[src*="ProductImage"]')
                img_url = None
                if img_el:
                    src = img_el.get("src", "")
                    img_url = f"https://www.upharmmall.co.kr{src}" if src.startswith("/") else src

                display_name = f"{name} ({spec})" if spec else name

                extra = {}
                if maker:
                    extra["제조사"] = maker

                products.append(Product(
                    name=display_name,
                    price=price,
                    unit_price=spec if spec else None,
                    url=search_url,
                    site_name=self.site_name,
                    image_url=img_url,
                    in_stock=price > 0 and not self.soldout_mark(row),  # v11.4: 품절 표시 보조 판정
                    extra_info=extra,
                ))
            except Exception:
                continue

        products.sort(key=lambda p: p.price if p.price > 0 else 999999999)
        return products[:max_results]


class HMPMallCrawler(BaseCrawler):
    """
    한미몰 (hmpmall.co.kr) 전용 크롤러.

    검색 흐름 (확인됨):
      1. 로그인: DWR(Direct Web Remoting) POST — v3.7에서 더미 계정으로 직접 확인:
         - DWR 3 CSRF 보호 때문에 세션 핸드셰이크가 필수. 이전 코드처럼
           scriptSessionId를 임의로 만들어 보내면 계정 검증 전에
           `handleBatchException(... 'CSRF Security Error')`로 거부됨
           (응답은 HTTP 200이라 기존 코드는 이를 성공으로 오판했음).
         - 올바른 순서: GET /login.do(JSESSIONID) →
           POST /dwr/call/plaincall/__System.generateId.dwr →
           `handleCallback("0","0","<id>")`의 id를 DWRSESSIONID 쿠키로 설정 →
           scriptSessionId=<id>/<임의 10자>로 Login.execute 호출.
         - 실패 응답: handleCallback(..., {auth:null, isReceived:false,
           message:"아이디 또는 비밀번호를 잘못 입력하셨습니다 ...",
           ipCheckSuccess:"Y"}).
         - 성공 판정(v3.9, 사이트 login.js 확인): res.isReceived가 true이고
           ipCheckSuccess == "Y"면 성공. member.drmntYn == "Y"면 휴면 계정,
           member.changePasswordYn == "Y"면 비밀번호 변경 페이지로 보내지만
           로그인 자체는 성공.
         - ⚠️ 2026-10 무렵부터 hmpmall.co.kr → www.hmpmall.co.kr 301 리다이렉트가
           생김. aiohttp는 301을 따라가며 POST를 GET으로 바꾸고 본문을 버려서
           DWR 서버가 "Failed to find parameter: batchId"로 거부했음 → 모든
           주소를 www.hmpmall.co.kr로 직접 사용 (Chromium으로 실제 브라우저
           요청을 캡처해 확인).
      2. 검색:   /search/searchTwoStepListData.do → JSON
         - 비로그인이면 302로 /login.do HTML이 와서 JSON 파싱이 깨짐 →
           로그인 필요 오류로 변환
         - productList[].viewProductName: 상품명
         - productList[].minProductUnitPrice: 최저가
         - productList[].manufacturerName: 제조사
         - productList[].packingUnit: 포장단위
         - productList[].stockQuantity: 재고
         - productList[].productMasterImgUrl: 이미지
    """

    BASE            = "https://www.hmpmall.co.kr"
    LOGIN_URL       = "https://www.hmpmall.co.kr/dwr/call/plaincall/common/Login.execute.dwr"
    GENERATE_ID_URL = "https://www.hmpmall.co.kr/dwr/call/plaincall/__System.generateId.dwr"
    SEARCH_URL      = "https://www.hmpmall.co.kr/search/searchTwoStepListData.do"

    async def login(self):
        username = self.credentials.get("username", "")
        if not username:
            return
        password = get_site_password(self.config)
        if not password:
            raise LoginError(password_missing_message(self.config, self.site_name))

        await self._ensure_session()
        dwr_headers = {**self._headers, "Content-Type": "text/plain", "Referer": f"{self.BASE}/login.do"}

        async with self.session.get(f"{self.BASE}/login.do", headers=self._headers) as resp:
            await resp.text()

        gen_body = (
            "callCount=1\n"
            "c0-scriptName=__System\n"
            "c0-methodName=generateId\n"
            "c0-id=0\n"
            "batchId=0\n"
            "instanceId=0\n"
            "page=%2Flogin.do\n"
            "scriptSessionId=\n"
            "windowName=\n"
        )
        async with self.session.post(self.GENERATE_ID_URL, data=gen_body.encode("utf-8"), headers=dwr_headers) as resp:
            gen_text = await resp.text()
        m = re.search(r'handleCallback\("0","0","([^"]+)"\)', gen_text)
        if not m:
            em = re.search(r"message:'([^']*)'", gen_text)
            raise LoginError(f"'{self.site_name}' 로그인 실패: DWR 세션 발급 실패 ({em.group(1) if em else gen_text[:80]})")
        dwr_session_id = m.group(1)
        self.session.cookie_jar.update_cookies({"DWRSESSIONID": dwr_session_id}, response_url=YarlURL(self.BASE))
        page_id = "".join(random.choices("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789", k=10))

        dwr_body = (
            "callCount=1\n"
            "nextReverseAjaxIndex=0\n"
            "c0-scriptName=common/Login\n"
            "c0-methodName=execute\n"
            "c0-id=0\n"
            "c0-e1=string:\n"
            "c0-e2=string:2350001\n"
            f"c0-e3=string:{quote(username, safe=DWR_SAFE)}\n"
            f"c0-e4=string:{quote(password, safe=DWR_SAFE)}\n"
            "c0-e5=string:on\n"
            "c0-param0=Object_Object:{mallDivCode:reference:c0-e1, "
            "loginPathDivCode:reference:c0-e2, memId:reference:c0-e3, "
            "memPw:reference:c0-e4, cookieID:reference:c0-e5}\n"
            "batchId=1\n"
            "instanceId=0\n"
            "page=%2Flogin.do\n"
            f"scriptSessionId={dwr_session_id}/{page_id}\n"
        )
        async with self.session.post(self.LOGIN_URL, data=dwr_body.encode("utf-8"), headers=dwr_headers) as resp:
            reply = await resp.text()

        if "handleBatchException" in reply or "handleException" in reply:
            em = re.search(r"message:'([^']*)'", reply)
            raise LoginError(f"'{self.site_name}' 로그인 요청 거부: {em.group(1) if em else '서버 오류'}")
        if "handleCallback" not in reply:
            raise LoginError(f"'{self.site_name}' 로그인 실패: 예상하지 못한 DWR 응답 ({reply[:80]})")

        # 판정 기준은 사이트 login.js와 동일: res.isReceived → res.ipCheckSuccess
        # → res.member.drmntYn(휴면) / changePasswordYn(비밀번호 변경 권유, 로그인은 성공)
        em = re.search(r'message\s*:\s*"((?:[^"\\]|\\.)*)"', reply)
        msg = ""
        if em:
            try:
                msg = json.loads(f'"{em.group(1)}"')
            except ValueError:
                msg = em.group(1)
        msg = self.clean_text(msg)
        received = re.search(r"\bisReceived\s*:\s*(true|false)", reply)
        if not received or received.group(1) != "true":
            raise LoginError(f"'{self.site_name}' 로그인 실패: {msg or 'ID/비밀번호를 확인하세요.'}")
        ip_check = re.search(r'\bipCheckSuccess\s*:\s*"([^"]*)"', reply)
        if ip_check and ip_check.group(1) != "Y":
            raise LoginError(f"'{self.site_name}' 접속 IP가 비정상 IP로 분류되어 로그인할 수 없습니다")
        if re.search(r'\bdrmntYn\s*:\s*"Y"', reply):
            raise LoginError(f"'{self.site_name}' 휴면 계정입니다 — 사이트에서 휴면 해제 후 이용하세요")
        self.logged_in = True

    async def verify_login(self) -> bool:
        return self.logged_in

    async def search(self, query: str, max_results: int = 10) -> list:
        await self._ensure_session()

        # searchTwoStepListData.do JSON API 호출
        params = {
            "productName": query,
            "searchKeyword": query,
            "headerSearchKeyword": query,
            "skip": "1",
            "max": "10000",
            "orderFieldName": "MIN_PROD_PRC",
            "orderType": "ASC",
        }

        async with self.session.get(
            self.SEARCH_URL, params=params,
            headers={
                **self._headers,
                "Referer": f"{self.BASE}/search/searchTwoStepList.do",
                "X-Requested-With": "XMLHttpRequest",
            },
        ) as resp:
            if "login.do" in str(resp.url):
                raise LoginError(f"'{self.site_name}' 로그인이 필요합니다 (비로그인 상태로 검색 차단됨)")
            if resp.status != 200:
                return []
            data = await resp.json(content_type=None)

        product_list = data.get("productList", [])
        products = []

        for item in product_list:
            try:
                name = item.get("viewProductName") or item.get("productName", "")
                if not name:
                    continue

                # 가격: minProductUnitPrice (확인됨)
                price = item.get("minProductUnitPrice") or 0
                if item.get("mrInquiryPriceYn") == "Y":
                    price = 0  # MR문의 상품

                manufacturer = item.get("manufacturerName", "")
                packing_unit = item.get("packingUnit", "")
                stock = item.get("stockQuantity", 0)
                img_path = item.get("productMasterImgUrl", "")
                view_price = int(item.get("viewPrice") or 0)  # 정가 (할인 전)
                new_yn = item.get("newProductYn", "")

                img_url = f"https://www.hmpmall.co.kr{img_path}" if img_path else None

                extra = {}
                if manufacturer:
                    extra["제조사"] = manufacturer
                if view_price > 0 and view_price > price > 0:
                    extra["정가"] = f"₩{view_price:,}"
                if new_yn == "E":
                    stock = 0

                products.append(Product(
                    name=name,
                    price=price,
                    unit_price=packing_unit if packing_unit else None,
                    url=f"{self.BASE}/search/searchTwoStepList.do",
                    site_name=self.site_name,
                    image_url=img_url,
                    in_stock=self.stock_in(stock, default=False),
                    extra_info=extra,
                ))
            except Exception:
                continue

        products.sort(key=lambda p: p.price if p.price > 0 else 999999999)
        return products[:max_results]


class PlatPharmCrawler(BaseCrawler):
    """
    플랫팜 (platpharm.co.kr) 전용 크롤러.

    검색 흐름 (확인됨):
      1. 로그인: NextAuth.js 기반
         a. GET  /api/auth/csrf → csrfToken 획득
         b. POST /api/auth/callback/credentials → 세션 쿠키 설정
         c. GET  /api/auth/session → {accessToken, refreshToken} 획득
      2. 검색: GET https://api.platpharm.co.kr/v1/customers/search?qs={query}
         - Authorization: Bearer {accessToken}
         - payload.items[].productName: 상품명
         - payload.items[].price: 가격
         - payload.items[].std: 규격 (예: "(개)")
         - payload.items[].vendorName: 도매상
         - payload.items[].stockCount: 재고
    """

    WEB_BASE    = "https://www.platpharm.co.kr"
    API_BASE    = "https://api.platpharm.co.kr"
    CSRF_URL    = "https://www.platpharm.co.kr/api/auth/csrf"
    LOGIN_URL   = "https://www.platpharm.co.kr/api/auth/callback/credentials"
    SESSION_URL = "https://www.platpharm.co.kr/api/auth/session"
    SEARCH_URL  = "https://api.platpharm.co.kr/v1/customers/search"
    # v9.0: 사이트 JS(모듈 40910 L4 = NEXT_PUBLIC_CDN_URL||"https://cdn.platpharm.co.kr",
    # 이미지 = L4 + "/" + 경로, 없으면 로고)로 확인. 기존 api.../images/는 404.
    IMG_BASE    = "https://cdn.platpharm.co.kr/"

    def __init__(self, site_config: dict):
        super().__init__(site_config)
        self._access_token = None

    async def login(self):
        username = self.credentials.get("username", "")
        if not username:
            return
        password = get_site_password(self.config)
        if not password:
            raise LoginError(password_missing_message(self.config, self.site_name))

        await self._ensure_session()

        # 1) CSRF 토큰 획득
        async with self.session.get(self.CSRF_URL, headers=self._headers) as resp:
            csrf_data = await resp.json(content_type=None)
            csrf_token = csrf_data.get("csrfToken", "")

        if not csrf_token:
            raise LoginError(f"'{self.site_name}' CSRF 토큰 획득 실패")

        # 2) 로그인 POST (NextAuth credentials)
        login_data = {
            "email": username,
            "password": password,
            "redirect": "false",
            "callbackUrl": f"{self.WEB_BASE}/",
            "csrfToken": csrf_token,
            "json": "true",
        }

        async with self.session.post(
            self.LOGIN_URL, data=login_data,
            headers={
                **self._headers,
                "Content-Type": "application/x-www-form-urlencoded",
                "Referer": f"{self.WEB_BASE}/login",
                "Origin": self.WEB_BASE,
            },
        ) as resp:
            if resp.status != 200:
                raise LoginError(f"'{self.site_name}' 로그인 실패 (HTTP {resp.status})")

        # 3) 세션에서 accessToken 획득
        async with self.session.get(
            self.SESSION_URL,
            headers={**self._headers, "Referer": f"{self.WEB_BASE}/"},
        ) as resp:
            session_data = await resp.json(content_type=None)
            self._access_token = session_data.get("accessToken")

        if not self._access_token:
            raise LoginError(f"'{self.site_name}' 세션 토큰 획득 실패. ID/비밀번호를 확인하세요.")
        self.logged_in = True

    async def verify_login(self) -> bool:
        return bool(self._access_token)

    async def search(self, query: str, max_results: int = 10) -> list:
        if not self._access_token:
            raise LoginError(f"'{self.site_name}' 로그인이 필요합니다.")

        await self._ensure_session()

        url = f"{self.SEARCH_URL}?ver=0.0.1&qs={quote(query)}&perPage=10000"

        async with self.session.get(url, headers={
            **self._headers,
            "Authorization": f"Bearer {self._access_token}",
            "Accept": "application/json",
            "Referer": f"{self.WEB_BASE}/search?qs={quote(query)}",
        }) as resp:
            if resp.status == 401:
                raise LoginError(f"'{self.site_name}' 인증 만료. 다시 로그인하세요.")
            resp.raise_for_status()
            data = await resp.json(content_type=None)

        items = data.get("payload", {}).get("items", [])
        products = []

        for item in items:
            try:
                name = item.get("productName", "")
                if not name:
                    continue

                price = item.get("price") or 0
                std = item.get("std", "")  # "(개)", "(Box)" 등
                vendor = item.get("vendorName", "")
                stock = 1 if self.stock_in(item.get("stockCount"), default=False) else 0
                status = item.get("status", "")
                category = item.get("cateName", "")
                thumb = item.get("thumbImg1", "")
                consumer_price = item.get("consumerPrice") or 0

                # 규격을 이름에 포함
                display_name = f"{name} {std}" if std else name

                img_url = self.abs_img_url(thumb, self.IMG_BASE) if thumb else None
                self.note_img_sample(item, missing=not img_url)

                extra = {}
                if vendor:
                    extra["제조사"] = vendor
                if category:
                    extra["카테고리"] = category
                if consumer_price and consumer_price > price > 0:
                    extra["소비자가"] = f"₩{consumer_price:,}"

                # 배송 정보
                delivery = item.get("deliveryInfo", {})
                cutoff = delivery.get("cutoffTime", "")
                if cutoff:
                    extra["주문마감"] = f"{cutoff[:2]}:{cutoff[2:]}" if len(cutoff) == 4 else cutoff

                products.append(Product(
                    name=display_name,
                    price=price,
                    unit_price=std if std else None,
                    url=f"{self.WEB_BASE}/search?qs={quote(query)}",
                    site_name=self.site_name,
                    image_url=img_url,
                    in_stock=stock > 0 and status == "PD_SALE",
                    extra_info=extra,
                ))
            except Exception:
                continue

        products.sort(key=lambda p: p.price if p.price > 0 else 999999999)
        return products[:max_results]


class SaeroPharmCrawler(BaseCrawler):
    """
    새로팜 (saeropharm.com) 전용 크롤러.

    검색 흐름 (확인됨):
      1. 로그인 1단계: POST /front/ajax/login/loginCheckAjaxEncrypt.do
         - JSON body: {userId, userPw(base64), userAgent, cookieUserIdChk}
         - 비밀번호: b64EncodeUnicode() = Base64 인코딩
         - 응답 JSON: {"result":"success","flag":"4","returnUrl":"https://.../
           w/login/loginCheckUsingEncryptOTP.do?userId=...&userOTP=...
           &cookieUserIdChk=...&userAgent="}
         - ⚠️ flag=="4"는 아이디/비밀번호 확인만 통과했다는 뜻이지 로그인
           완료가 아님 — 이 응답의 Set-Cookie는 `__smVisitorID`(방문자 추적용)
           /`cookieUserId`(아이디 기억용)뿐이고 실제 인증 세션 쿠키가 아님.
      2. 로그인 2단계(필수): 1단계 응답의 `returnUrl`을 그대로 한 번 더 GET해야
         실제 인증 세션이 완성됨(OTP 토큰 기반 리다이렉트 완료 — 대웅더샵과
         동일한 2단계 SSO 패턴). 이 단계를 생략하면 이후 요청이 전부 비로그인
         상태로 처리되어 검색 결과가 "로그인이 필요합니다" 알럿과 함께 0건이 됨.
      3. 검색: GET /w/product/searchProductList.do?mainSchValue={query}
         - HTML 파싱: div.prd-item[data-no] → 상품 목록
         - p.name: 상품명
         - p.text: 규격 (예: "(1매)", "5매(1EA)")
         - p.amount: 최저가 (예: "230원~")
    """

    BASE       = "https://www.saeropharm.com"
    LOGIN_URL  = "https://www.saeropharm.com/front/ajax/login/loginCheckAjaxEncrypt.do"
    SEARCH_URL = "https://www.saeropharm.com/w/product/searchProductList.do"

    async def login(self):
        username = self.credentials.get("username", "")
        if not username:
            return
        password = get_site_password(self.config)
        if not password:
            raise LoginError(password_missing_message(self.config, self.site_name))

        await self._ensure_session()

        # 비밀번호 Base64 인코딩 (b64EncodeUnicode)
        pw_b64 = base64.b64encode(password.encode("utf-8")).decode("utf-8")

        login_data = {
            "userId": username,
            "userPw": pw_b64,
            "userAgent": "",
            "cookieUserIdChk": "N",
        }

        async with self.session.post(
            self.LOGIN_URL,
            json=login_data,
            headers={
                **self._headers,
                "Content-Type": "application/json; charset=utf-8",
                "Referer": f"{self.BASE}/front/login/login.do",
                "Origin": self.BASE,
            },
        ) as resp:
            if resp.status != 200:
                raise LoginError(f"'{self.site_name}' 로그인 실패 (HTTP {resp.status})")
            data = await resp.json(content_type=None)
            flag = str(data.get("flag", ""))
            if flag == "0":
                raise LoginError(f"'{self.site_name}' 아이디 또는 비밀번호가 잘못되었습니다.")
            elif flag == "2":
                raise LoginError(f"'{self.site_name}' 회원가입 승인 중입니다.")
            elif flag != "4":
                raise LoginError(f"'{self.site_name}' 로그인 실패 (flag={flag})")

        # flag=="4"는 아이디/비밀번호 확인만 통과했다는 뜻 — 응답의 returnUrl을
        # 한 번 더 GET해야 실제 인증 세션(OTP 리다이렉트)이 완성됨. 이 단계를
        # 건너뛰면 이후 요청이 비로그인 상태로 처리되어 검색이 0건이 됨.
        return_url = data.get("returnUrl", "")
        if not return_url:
            raise LoginError(f"'{self.site_name}' 로그인 실패 — returnUrl 없음")
        async with self.session.get(return_url, headers=self._headers) as resp2:
            await resp2.text()

        self.logged_in = True

    async def verify_login(self) -> bool:
        return self.logged_in

    async def search(self, query: str, max_results: int = 10) -> list:
        await self._ensure_session()

        search_url = f"{self.SEARCH_URL}?mainSchValue={quote(query)}"
        async with self.session.get(search_url, headers={
            **self._headers, "Referer": f"{self.BASE}/w/main.do",
        }) as resp:
            html = await resp.text()

        soup = BeautifulSoup(html, "html.parser")
        products = []

        # 상품: div.prd-item[data-no] (확인됨)
        items = soup.select("div.prd-item[data-no]")

        for item in items:
            try:
                good_sno = item.get("data-no", "")

                # 상품명: p.name
                name_el = item.select_one("p.name")
                name = self.clean_text(name_el.get_text()) if name_el else ""
                if not name:
                    continue

                # 규격: p.text → "(1매)", "5매(1EA)", "대형(5매)" 등
                spec_el = item.select_one("p.text")
                spec = self.clean_text(spec_el.get_text()) if spec_el else ""

                # 가격: p.amount → "230원~", "1,150원~"
                price = 0
                price_el = item.select_one("p.amount")
                if price_el:
                    price_text = price_el.get_text()
                    price = self.extract_price(price_text)

                # 이미지 (v10.0: lazy-load 속성·상대 주소 공통 처리, 진단 샘플)
                img_el = item.select_one(".thumbs img")
                img_url = self.abs_img_url(self.pick_img_src(img_el), self.base_url + "/")
                self.note_img_sample(str(item), missing=not img_url)

                display_name = f"{name} ({spec})" if spec else name

                products.append(Product(
                    name=display_name,
                    price=price,
                    unit_price=spec if spec else None,
                    url=search_url,
                    site_name=self.site_name,
                    image_url=img_url,
                    in_stock=price > 0 and not self.soldout_mark(item),  # v11.4: 품절 표시 보조 판정
                    extra_info={},
                ))
            except Exception:
                continue

        products.sort(key=lambda p: p.price if p.price > 0 else 999999999)
        return products[:max_results]


class PharmNutritionCrawler(BaseCrawler):
    """
    팜뉴트리션 (pharmnutrition.co.kr) 전용 크롤러.

    그누보드(PHP) 기반 쇼핑몰.

    검색 흐름:
      1. 로그인: POST /bbs/login_check.php
         - 필드: mb_id, mb_password, url, auto_login=on
         - 성공 시 Location 헤더로 메인 페이지 리다이렉트
      2. 검색 목록 (v3.2에서 DevTools 재확인 후 수정): GET /shop/search.php?q={query}
         - ⚠️ 사이트가 Tailwind 기반 테마로 전면 개편되면서 검색 목록 URL이
           `/shop/list_all.php?stx=`에서 `/shop/search.php?q=`로 바뀌어 있었음
           (기존 URL은 더 이상 유효한 검색 결과를 주지 않아 it_id를 하나도
           못 뽑고 조용히 0건이 되던 원인). 상품 상세 페이지 구조는 리뉴얼
           이후에도 동일 id들을 유지하고 있어 그대로 재사용.
         - HTML에 가격 없음 → <a href="/shop/item.php?it_id=XXXX"> 에서 it_id 추출
      3. 상품 상세: GET /shop/item.php?it_id={it_id} (비동기 병렬, id 구조는
         리뉴얼 후에도 유지됨 — 확인됨)
         - <input id="it_price" value="12500"> → 가격 (현재는 hidden input)
         - <h2 id="sit_title"> → 상품명
         - <p>포장단위 : ...</p> → 규격
         - data-base-cost 속성 → 배송비
    """

    BASE       = "https://www.pharmnutrition.co.kr"
    LOGIN_URL  = "https://www.pharmnutrition.co.kr/bbs/login_check.php"
    SEARCH_URL = "https://www.pharmnutrition.co.kr/shop/search.php"
    ITEM_URL   = "https://www.pharmnutrition.co.kr/shop/item.php"

    async def login(self):
        username = self.credentials.get("username", "")
        if not username:
            return
        password = get_site_password(self.config)
        if not password:
            raise LoginError(password_missing_message(self.config, self.site_name))

        await self._ensure_session()

        login_data = {
            "url": self.BASE,
            "mb_id": username,
            "mb_password": password,
            "auto_login": "on",
        }

        async with self.session.post(
            self.LOGIN_URL, data=login_data,
            headers={
                **self._headers,
                "Content-Type": "application/x-www-form-urlencoded",
                "Referer": f"{self.BASE}/bbs/login.php",
                "Origin": self.BASE,
            },
            allow_redirects=False,
        ) as resp:
            location = resp.headers.get("Location", "")
            body = await resp.text()

        # 성공: 그누보드 goto_url() → 302 Location(로그인 페이지 아닌 곳)
        # 실패: HTTP 200 오류안내 페이지 + alert("가입된 회원아이디가 아니거나
        #       비밀번호가 틀립니다...") + location.replace(".../bbs/login.php")
        target = location or self.extract_js_redirect(body) or ""
        if target and "login.php" not in target:
            self.logged_in = True
            return
        alert_msg = self.extract_alert(body) or "ID/비밀번호를 확인하세요."
        raise LoginError(f"'{self.site_name}' 로그인 실패: {alert_msg}")

    async def verify_login(self) -> bool:
        return self.logged_in

    async def search(self, query: str, max_results: int = 10) -> list:
        await self._ensure_session()

        # 1) 검색 목록에서 it_id 추출
        search_url = f"{self.SEARCH_URL}?q={quote(query)}"
        async with self.session.get(search_url, headers={
            **self._headers, "Referer": self.BASE,
        }) as resp:
            html = await resp.text()

        soup = BeautifulSoup(html, "html.parser")

        # <a href=".../shop/item.php?it_id=XXXX"> 패턴 추출
        # it_id는 숫자만이 아니라 "Z-HF016"처럼 영문/하이픈이 섞여 있음
        it_ids = []
        seen = set()
        for a in soup.select('a[href*="item.php?it_id="]'):
            href = a.get("href", "")
            m = re.search(r"it_id=([^&\"'#\s]+)", href)
            if m:
                it_id = m.group(1)
                if it_id not in seen:
                    seen.add(it_id)
                    it_ids.append(it_id)

        if not it_ids:
            return []

        # 2) 상품 상세 페이지 병렬 요청 (세마포어 5개 제한)
        sem = asyncio.Semaphore(5)

        async def fetch_item(it_id: str) -> dict | None:
            async with sem:
                try:
                    url = f"{self.ITEM_URL}?it_id={it_id}"
                    async with self.session.get(url, headers={
                        **self._headers, "Referer": search_url,
                    }) as resp:
                        item_html = await resp.text()

                    s = BeautifulSoup(item_html, "html.parser")

                    # 상품명: <h2 id="sit_title">
                    name_el = s.find("h2", {"id": "sit_title"})
                    if not name_el:
                        return None
                    # sound_only span 제거
                    for span in name_el.select(".sound_only"):
                        span.decompose()
                    name = self.clean_text(name_el.get_text())
                    if not name:
                        return None

                    # 가격: <input id="it_price" value="XXXX">
                    price_el = s.find("input", {"id": "it_price"})
                    price = int(price_el["value"]) if price_el and price_el.get("value") else 0

                    # 규격: 포장단위 : ... 텍스트
                    spec = ""
                    for p_el in s.select(".sit_ov_info p, .sit_ov p, article p"):
                        txt = p_el.get_text()
                        if "포장단위" in txt:
                            spec = txt.split(":", 1)[-1].strip()
                            break

                    # 배송비: data-base-cost 속성
                    ship_el = s.find(id="it_send_cost_display")
                    ship_fee = int(ship_el.get("data-base-cost", 0)) if ship_el else 0

                    # 이미지: og:image 메타태그 우선
                    img_url = None
                    og_img = s.find("meta", {"property": "og:image"})
                    if og_img:
                        img_url = og_img.get("content", "")

                    return {
                        "name": name, "price": price, "spec": spec,
                        "ship_fee": ship_fee, "img_url": img_url,
                        "url": url,
                    }
                except Exception:
                    return None

        results = await asyncio.gather(*[fetch_item(i) for i in it_ids[:max_results * 3]])

        products = []
        for r in results:
            if not r or r["price"] <= 0:
                continue
            display_name = f"{r['name']} ({r['spec']})" if r["spec"] else r["name"]
            products.append(Product(
                name=display_name,
                price=r["price"],
                unit_price=r["spec"] if r["spec"] else None,
                url=r["url"],
                site_name=self.site_name,
                image_url=r["img_url"],
                shipping_fee=r["ship_fee"] if r["ship_fee"] > 0 else None,
                in_stock=True,
                extra_info={},
            ))

        products.sort(key=lambda p: p.price if p.price > 0 else 999999999)
        return products[:max_results]


class DesimoneCrawler(BaseCrawler):
    """
    드시모네 약국몰 (hsaless.cafe24.com) 전용 크롤러.

    Cafe24 플랫폼 기반 쇼핑몰.

    검색 흐름 (v3.6에서 DevTools 실캡쳐로 재확인):
      1. 로그인 — 기존 코드가 세 가지로 틀려서 항상 실패하고 있었음:
         a. `member_login_csrf`(JWT) 필수. ⚠️ v3.7에서 재확인: 이 값은 로그인
            페이지 HTML에 없음 — 페이지 JS가 POST /shop{N}/api/member/
            LoginSaveid (body "&mode=logoff") 응답의 data.csrf_key/
            csrf_token을 폼에 주입하는 구조. v3.6은 HTML에서 찾아 항상 빈
            값이었고, 토큰 없이 POST하면 HTTP 403이 오는데 이를 성공으로
            오판했음. 실패 응답(더미 계정 확인): HTTP 200 + alert('아이디
            또는 비밀번호가 일치하지 않습니다.').
         b. GET  /exec/front/Member/loginKey → JSON `{"sIsPass":"T","sKey":"..."}`.
            ⚠️ sLoginKey는 로그인 페이지에 박힌 고정값이 아니라 시도마다 이
            엔드포인트에서 새로 발급받는 토큰. 기존 코드는 로그인 페이지
            HTML/스크립트에서 32자리 hex를 정규식으로 찾으려 했는데, 실제
            로그인 페이지엔 그런 값이 없어 항상 빈 문자열이었음.
         c. POST /exec/front/Member/login/ (multipart/form-data) — 필드:
            returnUrl, forbidIpUrl, certificationUrl, sIsSnsCheckid(빈값),
            sProvider(빈값), ch_ref(빈값), checkoutToken(빈값), member_id,
            member_passwd(평문), check_save_id=T, member_login_csrf(a에서
            추출), sLoginKey(b의 sKey). ⚠️ 기존 코드는 sIsSnsCheckid 필드에
            실수로 다음 필드명 문자열 "sProvider"를 값으로 넣고 sProvider
            필드 자체는 안 보냈음(ch_ref/checkoutToken도 동일한 실수) —
            즉 sIsSnsCheckid="sProvider"처럼 필드명이 값으로 밀려 들어가
            있었고 sProvider/checkoutToken 필드는 누락되어 있었음.
         d. (v3.9 JS 재확인) MemberAction.login 순서: loginKey 발급 →
            POST /exec/front/Member/CheckCaptcha/ ({"passed":true,
            "captcha_layer":false}; true면 캡차 레이어만 띄우고 제출 안 함)
            → https에서는 AuthSSL.bIsSsl=false라 SSL 암호화 없이 폼을 평문
            그대로 제출(disabledSslSubmit). 메이크샵 이전회원 검사
            (js-check_makeshop_login)는 이 몰에 없음. 이 몰은 카카오/네이버/
            구글/Apple/페이스북/LINE 간편로그인을 지원 — 간편로그인 가입
            계정은 사이트 비밀번호가 없어 ID/PW 로그인이 "아이디 또는
            비밀번호가 일치하지 않습니다."로 실패함.
      2. 검색: GET /product/search.html?keyword={query}
         - a.name span → 상품명
         - li[rel="판매가"] span.content span → 가격 (예: "9,900원")
         - li[rel="상품요약정보"] span.content span → 요약/규격
    """

    BASE        = "https://hsaless.cafe24.com"
    LOGIN_PAGE  = "https://hsaless.cafe24.com/member/login.html"
    LOGIN_KEY_URL = "https://hsaless.cafe24.com/exec/front/Member/loginKey"
    LOGIN_URL   = "https://hsaless.cafe24.com/exec/front/Member/login/"
    CHECK_CAPTCHA_URL = "https://hsaless.cafe24.com/exec/front/Member/CheckCaptcha/"
    SEARCH_URL  = "https://hsaless.cafe24.com/product/search.html"

    async def login(self):
        username = self.credentials.get("username", "")
        if not username:
            return
        password = get_site_password(self.config)
        if not password:
            raise LoginError(password_missing_message(self.config, self.site_name))

        await self._ensure_session()

        # 0) 메인 페이지 방문으로 Cafe24 세션 쿠키 사전 수집
        try:
            await self.session.get(self.BASE, headers=self._headers)
        except Exception:
            pass

        async with self.session.get(self.LOGIN_PAGE, headers=self._headers) as resp:
            html = await resp.text()
        shop_m = re.search(r"SDE_SHOP_NUM\s*[:=]\s*['\"]?(\d+)", html)
        shop_num = shop_m.group(1) if shop_m else "1"

        # 1) member_login_csrf(JWT)는 로그인 페이지 HTML에 없고, 페이지 JS가
        #    /shop{N}/api/member/LoginSaveid 응답의 data.csrf_key/csrf_token을
        #    폼 hidden 필드로 주입함 (Cafe24 ECHOSTING-626783)
        ajax_headers = {
            **self._headers,
            "Referer": self.LOGIN_PAGE,
            "X-Requested-With": "XMLHttpRequest",
            "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        }
        csrf_key, csrf_token = "member_login_csrf", ""
        async with self.session.post(
            f"{self.BASE}/shop{shop_num}/api/member/LoginSaveid",
            data="&mode=logoff", headers=ajax_headers,
        ) as resp:
            saveid = await resp.json(content_type=None)
        csrf_data = (saveid or {}).get("data") or {}
        csrf_key = csrf_data.get("csrf_key") or csrf_key
        csrf_token = csrf_data.get("csrf_token", "")
        if not csrf_token:
            raise LoginError(f"'{self.site_name}' 로그인 실패: 보안 토큰(member_login_csrf) 발급 실패")

        # 2) sLoginKey는 로그인 시도마다 별도 엔드포인트에서 새로 발급받아야 함
        async with self.session.post(self.LOGIN_KEY_URL, headers=ajax_headers) as resp:
            key_data = await resp.json(content_type=None)
        login_key = (key_data or {}).get("sKey", "")

        # 브라우저도 제출 직전에 호출 — 실패 누적 시 captcha_layer=true면 캡차
        # 레이어를 띄우고 일반 제출을 하지 않음
        async with self.session.post(self.CHECK_CAPTCHA_URL, headers=ajax_headers) as resp:
            captcha = await resp.json(content_type=None)
        if isinstance(captcha, dict) and captcha.get("captcha_layer") is True:
            raise LoginError(
                f"'{self.site_name}' 로그인 실패 누적으로 자동입력방지(캡차) 입력이 필요합니다 — "
                "브라우저에서 한 번 로그인한 뒤 다시 시도하세요"
            )

        # 3) multipart/form-data 로그인 POST
        import aiohttp as _aiohttp
        form = _aiohttp.FormData()
        form.add_field("returnUrl",           self.BASE + "/")
        form.add_field("forbidIpUrl",         "/index.html")
        form.add_field("certificationUrl",    "/intro/adult_certification.html")
        form.add_field("sIsSnsCheckid",       "")
        form.add_field("sProvider",           "")
        form.add_field("ch_ref",              "")
        form.add_field("checkoutToken",       "")
        form.add_field("member_id",           username)
        form.add_field("member_passwd",       password)
        form.add_field("check_save_id",       "T")
        form.add_field(csrf_key,              csrf_token)
        form.add_field("sLoginKey",           login_key)

        post_headers = {k: v for k, v in self._headers.items() if k.lower() != "content-type"}
        post_headers.update({"Referer": self.LOGIN_PAGE, "Origin": self.BASE})

        async with self.session.post(
            self.LOGIN_URL, data=form,
            headers=post_headers,
            allow_redirects=False,
        ) as resp:
            status = resp.status
            location = resp.headers.get("Location", "")
            resp_html = await resp.text()

        # 실패(확인됨): HTTP 200 + alert('아이디 또는 비밀번호가 일치하지
        #   않습니다.') + location.replace('.../member/login.html')
        # CSRF 검증 실패(확인됨): HTTP 403 오류 페이지
        if status >= 400:
            raise LoginError(f"'{self.site_name}' 로그인 요청 거부 (HTTP {status})")
        target = location or self.extract_js_redirect(resp_html) or ""
        if "member/login" in target.lower():
            alert_msg = self.extract_alert(resp_html) or "ID/비밀번호를 확인하세요."
            raise LoginError(
                f"'{self.site_name}' 로그인 실패: {alert_msg} "
                "(카카오/네이버 등 간편로그인으로 가입한 계정은 사이트 비밀번호가 없어 ID/PW 로그인 불가)"
            )
        self.logged_in = True


    async def verify_login(self) -> bool:
        return self.logged_in

    async def search(self, query: str, max_results: int = 10) -> list:
        await self._ensure_session()

        search_url = f"{self.SEARCH_URL}?keyword={quote(query)}"
        async with self.session.get(search_url, headers={
            **self._headers, "Referer": self.BASE,
        }) as resp:
            html = await resp.text()

        soup = BeautifulSoup(html, "html.parser")
        products = []

        # Cafe24 검색 결과: .xans-search-listitem 또는 상품 래퍼
        items = soup.select("li.xans-record-, .prd-item, .item, .product-item")
        # 실패 시 description 블록으로 폴백
        if not items:
            items = soup.select("div.description")

        for item in items[:max_results * 3]:
            try:
                # 상품명: a.name 안의 마지막 span
                name_el = item.select_one("a.name")
                if not name_el:
                    continue
                spans = name_el.select("span:not(.title):not(.displaynone)")
                name = self.clean_text(spans[-1].get_text()) if spans else self.clean_text(name_el.get_text())
                if not name:
                    continue

                # 상품 URL
                href = name_el.get("href", "")
                prod_url = f"{self.BASE}{href}" if href.startswith("/") else href

                # 가격: li[rel="판매가"] span.content span
                price = 0
                price_li = item.select_one('li[rel="판매가"]')
                if price_li:
                    price_span = price_li.select_one("span.content span")
                    if price_span:
                        price = self.extract_price(price_span.get_text())

                # 요약/규격: li[rel="상품요약정보"]
                spec = ""
                spec_li = item.select_one('li[rel="상품요약정보"]')
                if spec_li:
                    spec_span = spec_li.select_one("span.content span")
                    if spec_span:
                        spec = self.clean_text(spec_span.get_text())

                # 소비자가 (정가)
                consumer_price = 0
                cons_li = item.select_one('li[rel="소비자가"]')
                if cons_li:
                    cons_span = cons_li.select_one("span.content span")
                    if cons_span:
                        consumer_price = self.extract_price(cons_span.get_text())

                # 이미지
                img_el = item.select_one("img")
                img_url = img_el.get("src", "") if img_el else None
                if img_url and img_url.startswith("//"):
                    img_url = "https:" + img_url

                display_name = f"{name} ({spec})" if spec else name

                extra = {}
                if consumer_price > price > 0:
                    extra["소비자가"] = f"₩{consumer_price:,}"

                products.append(Product(
                    name=display_name,
                    price=price,
                    unit_price=spec if spec else None,
                    url=prod_url or search_url,
                    site_name=self.site_name,
                    image_url=img_url,
                    in_stock=price > 0 and not self.soldout_mark(item),  # v11.4: 품절 표시 보조 판정
                    extra_info=extra,
                ))
            except Exception:
                continue

        products.sort(key=lambda p: p.price if p.price > 0 else 999999999)
        return products[:max_results]


class PharmStreetCrawler(BaseCrawler):
    """
    팜스트리트 보령 (pharm-street.com) 전용 크롤러.

    JSP 기반 의약품 도매몰.

    검색 흐름 (확인됨):
      1. 로그인: POST /login?site_inflow_path=SIP001 (AJAX/XHR, X-Requested-With 필요)
         - 필드: loginId, password, HANYAK_ACC_DT(고정), sid, encId
         - 응답: JSON {"retCd": ..., "retMsg": "..."} (HTML 리다이렉트 아님)
           사이트 JS 분기(v3.8 확인): Y=성공, C=로그인 성공이지만 비밀번호 변경
           페이지로 이동(retMsg는 "Success"), D=휴면 계정, 그 외=alert(retMsg).
           실패 예: {"retCd":"N","retMsg":"아이디와 비밀번호를 확인해주세요."}.
           v3.7까지는 Y만 성공으로 봐서 C 계정이 "로그인 실패: Success"로 떴음.
      2. 검색: GET /search/searchPage?query={query}&collection=c_goods&top_totalCount=100
         - dl 요소 파싱
         - dt > em           → 상품명 (highlight span 제거)
         - dd.price > em.price_highlight → 가격 (숫자만)
         - dd > strong       → 제조사
    """

    BASE       = "https://www.pharm-street.com"
    LOGIN_URL  = "https://www.pharm-street.com/login?site_inflow_path=SIP001"
    SEARCH_URL = "https://www.pharm-street.com/search/searchPage"
    TOP_SEARCH_FIELD = ("GOOD_ID,GOOD_NM_WEB/100,GOOD_NM_WEB_KMA/100,GOOD_NM_WEB_NON_BLANK/100,"
                        "GOOD_NM_WEB_CHOSUNG/100,GOOD_NM_ENG,GOOD_NM_ENG_KMA,MAKER_NM_KOR/50,"
                        "MAKER_NM_KOR_KMA/50,INSURANCE_CD,INSURANCE_CD_MATRIX,EFFECT_TXT,EFFECT_TXT,"
                        "CONSTRUCT_TXT,CONSTRUCT_TXT_KMA,EFFECT_TXT_KMA,GOOD_STD,SEARCH_WORD,"
                        "MAKER_NM_ENG,STANDARD_CD,STANDARD_CD_MATRIX")
    TOP_SORT = ("ORDERBY1/ASC,ORDERBY2/ASC,ORDERBY3/ASC,RANK/DESC,GOOD_NM_WEB/ASC,"
                "ORDER_CNT/DESC,GOOD_DV_CD/ASC,PACK_CNT/ASC")

    @staticmethod
    def _mask(v: str) -> str:
        v = v or ""
        return f"{v[:4]}…(len={len(v)})" if len(v) > 4 else f"(len={len(v)})"

    def _trace_resp(self, label: str, resp):
        """요청마다 리다이렉트 경로·Set-Cookie(값 마스킹)·쿠키 상태를 기록(v4.2).
        retCd=C 로그인 직후 세션이 사라지는 원인을 실계정 흐름으로 확인하기 위함."""
        if not hasattr(self, "trace"):
            self.trace = []
        for r in [*resp.history, resp]:
            self.trace.append(f"[{label}] {r.method} {r.url} → HTTP {r.status}"
                              + (f"  Location: {r.headers.get('Location')}" if r.headers.get("Location") else ""))
            for sc in r.headers.getall("Set-Cookie", []):
                name, _, rest = sc.partition("=")
                value, _, attrs = rest.partition(";")
                self.trace.append(f"    Set-Cookie: {name}={self._mask(value)};{attrs}")
        jar = ", ".join(f"{c.key}={self._mask(c.value)}@{c['domain'] or '-'}{c['path'] or ''}"
                        for c in self.session.cookie_jar)
        self.trace.append(f"    쿠키: {jar or '(없음)'}")

    def _save_trace(self) -> str:
        return self.save_debug("로그인흐름", "\n".join(getattr(self, "trace", [])), ext="txt")

    async def login(self):
        username = self.credentials.get("username", "")
        if not username:
            return
        password = get_site_password(self.config)
        if not password:
            raise LoginError(password_missing_message(self.config, self.site_name))

        await self._ensure_session()

        # 세션 쿠키(JSESSIONID 등) 확보를 위해 메인 페이지를 먼저 방문
        async with self.session.get(f"{self.BASE}/", headers=self._headers) as resp:
            await resp.text()
            self._trace_resp("첫 페이지", resp)

        login_data = {
            "HANYAK_ACC_DT": "2023-02-21",
            "sid":    "",
            "encId":  "",
            "loginId":  username,
            "password": password,
        }

        # 실제로는 일반 폼 제출이 아니라 AJAX(XHR) 호출이며 JSON으로 응답함
        async with self.session.post(
            self.LOGIN_URL, data=login_data,
            headers={
                **self._headers,
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                "Referer": f"{self.BASE}/",
                "Origin":  self.BASE,
                "X-Requested-With": "XMLHttpRequest",
            },
        ) as resp:
            self._trace_resp("로그인", resp)
            data = await resp.json(content_type=None)
        self.trace.append("    응답: " + ", ".join(
            f"{k}={v if k in ('retCd', 'retMsg') else self._mask(str(v))}" for k, v in data.items()))

        # 사이트 로그인 JS의 분기 그대로: Y=성공, C=로그인은 됐지만 비밀번호
        # 장기 미변경으로 변경 페이지로 보냄, D=휴면 계정 전환 페이지로 보냄
        ret_cd = str(data.get("retCd", ""))
        ret_msg = data.get("retMsg") or "알 수 없는 오류"
        if ret_cd == "D":
            raise LoginError(f"'{self.site_name}' 휴면 계정입니다 — 사이트에서 휴면 해제 후 이용하세요")
        if ret_cd not in ("Y", "C"):
            raise LoginError(f"'{self.site_name}' 로그인 실패: {ret_msg} (retCd={ret_cd})")
        self.ret_cd = ret_cd

        # 브라우저와 같은 이동 경로를 그대로 밟음: Y → /main, C → 비밀번호 변경
        # 페이지. v3.9까지는 retCd만 보고 성공 처리해 "로그인 성공"이 떠도
        # 실제 세션이 쓸 수 있는 상태인지 확인하지 않았음.
        if ret_cd == "C":
            async with self.session.get(
                f"{self.BASE}/member/memberPasswdChange/{quote(username)}",
                headers={**self._headers, "Referer": f"{self.BASE}/"},
            ) as resp:
                self._trace_resp("비밀번호 변경 페이지", resp)
                self.pw_change_html = await resp.text()

        if not await self.verify_login():
            path = self._save_trace()
            if ret_cd == "C":
                self.save_debug("비밀번호변경페이지", self.pw_change_html)
                raise LoginError(
                    f"'{self.site_name}' 비밀번호 변경 권유 계정(retCd=C)이라 세션이 제한됩니다 — "
                    f"사이트에서 비밀번호를 변경(또는 '다음에 변경')한 뒤 다시 시도하세요 (진단 파일: {path})")
            raise LoginError(f"'{self.site_name}' 로그인 응답은 성공(retCd={ret_cd})이지만 메인 페이지 접근이 거부됩니다 (진단 파일: {path})")
        self.logged_in = True

    async def verify_login(self) -> bool:
        # 비로그인 세션은 /main이 302로 로그인 화면(/)에 보내짐(v4.0 확인)
        await self._ensure_session()
        async with self.session.get(f"{self.BASE}/main", headers={
            **self._headers, "Referer": f"{self.BASE}/",
        }) as resp:
            self._trace_resp("메인 페이지", resp)
            self.main_html = await resp.text()
            return urlparse(str(resp.url)).path.startswith("/main")

    async def search(self, query: str, max_results: int = 10) -> list:
        await self._ensure_session()

        # 헤더 검색 폼(#topSearch, GET)의 hidden 필드를 그대로 보냄(v4.0, 로그인
        # 후 레이아웃이 포함된 404 페이지에서 확인). v3.9는 top_searchField 등을
        # 빼고 top_sort/top_totalCount를 임의 값으로 보냈음.
        params = {
            "query":                query,
            "top_collection":       "c_goods",
            "top_totalCount":       "10",
            "top_searchField":      self.TOP_SEARCH_FIELD,
            "top_sort":             self.TOP_SORT,
            "top_tabId":            "c_goods_1",
            "collection":           "c_goods",
            "recommendKeywordType": "0",
            "recommendKeywordURL":  "",
            "recommendKeyword":     "",
            "temp_cnt":             "1",
            "seleted_goods_name":   "",
            "cursorPos":            "0",
            "cursorPosRecent":      "0",
            "searchUserId":         "",
        }
        search_url = f"{self.SEARCH_URL}?{'&'.join(f'{k}={quote(str(v))}' for k, v in params.items())}"

        async with self.session.get(search_url, headers={
            **self._headers,
            "Referer": f"{self.BASE}/main",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }) as resp:
            status = resp.status
            landed = str(resp.url)
            html = await resp.text()

        # 비로그인 세션이면 HTTP 200에 빈 본문이 옴(v3.8 확인) — 조용한 0건 대신 오류로.
        # 로그인 직후 /main 접근까지 확인했는데도 비면 세션 외 원인이므로 구분해 안내
        if not html.strip():
            main_ok = await self.verify_login()
            if not main_ok:
                raise LoginError(f"'{self.site_name}' 검색 시점에 로그인 세션이 끊겼습니다 (retCd={getattr(self, 'ret_cd', '?')})")
            path = self.save_debug("검색_메인페이지", getattr(self, "main_html", ""))
            raise LoginError(
                f"'{self.site_name}' 로그인 상태인데 검색 응답이 비어 있습니다 "
                f"(HTTP {status}, {landed}, retCd={getattr(self, 'ret_cd', '?')}) — 진단 파일: {path}")

        soup = BeautifulSoup(html, "html.parser")
        products = []

        # 상품: <dl> 안에 dt(상품명) + dd.price(가격)
        for dl in soup.select("dl"):
            try:
                # 상품명: dt > em (highlight span 제거)
                dt_el = dl.select_one("dt em")
                if not dt_el:
                    continue
                for span in dt_el.select(".highlight"):
                    span.replace_with(span.get_text())
                name = self.clean_text(dt_el.get_text())
                if not name:
                    continue

                # 가격: dd.price > em.price_highlight
                price = 0
                price_el = dl.select_one("dd.price em.price_highlight")
                if price_el:
                    price = self.extract_price(price_el.get_text())
                if price <= 0:
                    continue

                # 제조사: dd > strong
                maker = ""
                for dd in dl.select("dd strong"):
                    txt = self.clean_text(dd.get_text()).strip("[]").strip()
                    if txt:
                        maker = txt
                        break

                # 이미지 (v9.0): 사이트 이미지는 "//image.pharm-street.com/..." 형태(로그인
                # 페이지 실측) — 예전 코드는 "/"로 시작한다고 BASE를 붙여 주소가 깨졌음.
                # dl 안에 img가 없으면 상품 하나만 감싼 부모(썸네일 영역)에서 찾음.
                img_el = dl.select_one("img")
                parent = dl.parent
                if img_el is None and parent is not None and len(parent.find_all("dl")) == 1:
                    img_el = parent.select_one("img")
                img_url = self.abs_img_url(self.pick_img_src(img_el), search_url)
                self.note_img_sample(str(parent if parent is not None else dl), missing=not img_url)

                extra = {}
                if maker:
                    extra["제조사"] = maker

                products.append(Product(
                    name=name,
                    price=price,
                    unit_price=None,
                    url=search_url,
                    site_name=self.site_name,
                    image_url=img_url,
                    in_stock=not self.soldout_mark(dl),  # v11.4: 품절 표시 보조 판정
                    extra_info=extra,
                ))
            except Exception:
                continue

        # 상품을 하나도 못 뽑았는데 "검색결과 없음" 안내도 없으면 구조 변경으로 보고
        # 응답을 저장해 둠 (실계정으로만 볼 수 있는 페이지라 분석용으로 필요)
        if not products and not re.search(r"검색\s*결과가\s*없|결과가\s*없습니다", html):
            path = self.save_debug("검색결과", html)
            raise RuntimeError(f"'{self.site_name}' 검색 결과에서 상품 목록을 찾지 못했습니다(사이트 구조 변경 가능) — 진단 파일: {path}")

        products.sort(key=lambda p: p.price if p.price > 0 else 999999999)
        return products[:max_results]


class SmartPharmCrawler(BaseCrawler):
    """
    스마트팜 (smartpharm.co.kr) 전용 크롤러.

    Classic ASP 기반 도매 사이트.

    로그인 (재확인됨, DevTools 캡처): POST /Login/Login_Proc.asp
      - ⚠️ /Login/Login.asp는 로그인 "폼" 페이지일 뿐 처리 엔드포인트가 아님.
        실제 로그인 폼은 /Login/Login_Proc.asp로 POST됨 — 기존 코드가 Login.asp에
        POST하고 있어 실제로는 로그인이 되지 않았을 가능성이 높음 (검색 자체는
        에러 없이 되지만 비로그인 상태라 상품이 0건으로 보이는 문제의 원인으로 추정).
      - 필드(Payload 캡처로 확인): reURL(hidden, 빈값), UserID, UserPW
        — SaveID/AutoLogin 체크박스는 미체크 시 폼에서 아예 전송 안 되는 것으로
        보이나, 기존처럼 같이 보내도 무방(서버가 알 수 없는 필드는 무시하는 것으로 추정)
      - 암호화 없음 — 페이지에 crypto-js/aes.js 등이 없고 onsubmit 핸들러도 없어
        비밀번호를 평문으로 POST함 (HTTPS로만 보호됨)
      - 별도 토큰 없이 세션 쿠키로 인증 유지 (Set-Cookie: SMARTPHARM.CO.KR_USER-GUGUN 등).
        로그아웃은 /Login/Logout.asp
      - ⚠️ 응답 페이지도 EUC-KR — search()처럼 text(encoding="euc-kr")로 읽어야
        함. 지정 없이 읽으면 UTF-8로 오판해 UnicodeDecodeError 발생.
      - ⚠️ 로그인 폼이 화면에 안 보이는 iframe(name="Login_iFrm")으로 제출되는
        구조라 Login_Proc.asp 응답은 그 iframe 안에만 로드됨 — 브라우저 주소창/
        페이지는 전혀 안 바뀜. "Logout.asp"/"로그아웃" 텍스트로 성공을 판정하려던
        기존 로직은 이 응답에 그런 텍스트가 아예 없어 항상 실패로 오판했음.
        사용자가 실제 계정으로 성공/실패 두 경우 모두 캡처해 확인한 실제 판정
        기준:
        - 성공: `<script>parent.location.replace('/');</script>` (iframe 안
          스크립트가 부모 창을 메인 페이지로 이동시킴)
        - 실패: `<script>alert('아이디 또는 비밀번호가 잘못되었습니다.');</script>`
        따라서 `parent.location.replace(` 포함 여부로 판정해야 함.

    검색 (v4.0 DevTools 재캡처로 확인): 2단계
      1) POST /Goods/Goods.asp (상단 검색창 form TopSearchFrm 제출)
         필드 순서: TopSearchsCtg1, TopSearch_MakeCmp, TopSearch_CMP_NUM=0002,
         TopSearchGubun=1, SearchPage=Y, TopSearchKey(EUC-KR). 응답은 iframe을
         가진 껍데기 페이지라 상품 정보 없음.
      2) GET /Goods/Goods_List.asp?... (위 페이지 안 iframe, Referer=Goods.asp)
         — 상품 목록은 여기. ⚠️ v3.9까지는 1)을 건너뛰고 2)만 호출해서
         로그인 상태여도 상품 행이 없는 목록이 와 조용히 0건이었음
         (사용자 캡처: '쌍화' 검색 시 브라우저 4건 / 앱 0건, URL·행 구조는 동일).
    Goods_List.asp 파라미터:
      - TopSearchKey: 검색어. ⚠️ 페이지 characterSet이 EUC-KR이라 반드시
        EUC-KR로 인코딩해야 함 (UTF-8로 보내면 검색 결과가 안 나옴)
      - TopSearchGubun=1 (검색 대상: 상품명)
      - TopSearch_CMP_NUM=0002 — 숨김 select에 option이 1개뿐인 고정값
        (검색어와 무관, 항상 그대로 붙이면 됨)
      - ctg / TopSearchsCtg1: 카테고리 코드 (001 전문의약품 … 007 일반상품, 빈값=전체)
      - cmp / TopSearch_MakeCmp: 제조사 코드/명 (자동완성 텍스트박스, 보통 빈값)
      - pdnum: 빈값 (특정 상품코드 직접 조회용으로 추정)
      - 세션 쿠키 필요. 미로그인 시(v3.8 확인) HTTP 200에 목록 대신
        `top.location.replace('/Login/Login.asp?reURL=...')` 스크립트만 옴
        → 이 경우 0건이 아니라 로그인 세션 오류로 처리

    상품 목록 결과 (확인됨): 각 상품이 <tr id="GoodsTR"> 행으로 표시되며, 가격까지
    목록에 바로 노출되어 상세 페이지(Goods_View.asp) 조회 없이 파싱 가능.
      - a.list                → 상품명
      - td.smart_nomal (1번째) → 규격 (예: "20ml*5P", "12P", "500ml")
      - td.smart_nomal (2번째) → 제조사 (비어있을 수 있음)
      - td.smart_money2        → 공급가 (예: "2,010원")
      - tr의 onclick 속성 중 iPageGo('GoodsView', '/Goods/Goods_View.asp?Key=XXXX&cmp=')
        에서 Key를 추출해 상세 페이지 URL 구성 (a 태그 href는 javascript:void(0)이라
        직접 사용 불가)
      - img[src] — 이미지 없는 상품은 플레이스홀더(no36.gif)이므로 그 경우는 제외
    """

    BASE       = "https://www.smartpharm.co.kr"
    LOGIN_PAGE_URL = "https://www.smartpharm.co.kr/Login/Login.asp"
    LOGIN_URL  = "https://www.smartpharm.co.kr/Login/Login_Proc.asp"
    GOODS_URL  = "https://www.smartpharm.co.kr/Goods/Goods.asp"
    SEARCH_URL = "https://www.smartpharm.co.kr/Goods/Goods_List.asp"
    AROPAMALL_IMG = "https://www.aropamall.co.kr/FileFolder/Product/"

    async def login(self):
        username = self.credentials.get("username", "")
        if not username:
            return
        password = get_site_password(self.config)
        if not password:
            raise LoginError(password_missing_message(self.config, self.site_name))

        await self._ensure_session()

        login_data = {
            "reURL": "",
            "UserID": username,
            "UserPW": password,
        }

        async with self.session.post(
            self.LOGIN_URL, data=login_data,
            headers={
                **self._headers,
                "Content-Type": "application/x-www-form-urlencoded",
                "Referer": self.LOGIN_PAGE_URL,
                "Origin": self.BASE,
            },
        ) as resp:
            # ⚠️ EUC-KR 페이지 — encoding 지정 없이 text()를 호출하면 UTF-8로
            # 오판해 UnicodeDecodeError가 남 (search()와 동일한 문제)
            html = await resp.text(encoding="euc-kr", errors="ignore")
            login_status = resp.status

        # 서버 오류/방화벽 차단 응답을 "ID/비밀번호 확인"으로 오인하지 않도록
        if login_status != 200:
            raise LoginError(f"'{self.site_name}' 로그인 요청 실패 (HTTP {login_status})")

        # ⚠️ 로그인 폼이 iframe으로 제출되어 이 응답에는 "Logout.asp"/"로그아웃"
        # 같은 페이지 텍스트가 전혀 없음 — 실제 판정 기준은 iframe 안 스크립트가
        # 부모 창을 이동시키는 parent.location.replace(...) 존재 여부
        # (실패 시엔 이게 없고 alert(...)만 있음). 사용자가 실제 계정으로
        # 성공/실패 두 응답 모두 캡처해 확인함.
        if "parent.location.replace(" not in html:
            alert_msg = self.extract_alert(html) or "ID/비밀번호를 확인하세요."
            raise LoginError(f"'{self.site_name}' 로그인 실패: {alert_msg}")

        # 브라우저는 성공 스크립트에 따라 메인('/')으로 이동하므로 동일하게 방문
        async with self.session.get(f"{self.BASE}/", headers={**self._headers, "Referer": self.LOGIN_PAGE_URL}) as resp:
            await resp.read()
        self.logged_in = True

    async def verify_login(self) -> bool:
        return self.logged_in

    async def search(self, query: str, max_results: int = 10) -> list:
        await self._ensure_session()

        # ⚠️ EUC-KR(cp949) 인코딩 필수 — document.characterSet이 EUC-KR이라
        # UTF-8로 보내면 검색이 되지 않음
        query_enc = quote(query.encode("cp949", errors="ignore"))

        # 브라우저 흐름 그대로(v4.0, DevTools 캡처 확인): 상단 검색창이
        # POST /Goods/Goods.asp로 제출되고, 그 페이지 안 iframe이
        # GET /Goods/Goods_List.asp?...를 Referer=Goods.asp로 불러옴.
        # Goods.asp를 건너뛰고 Goods_List.asp만 부르면 로그인 상태여도 상품
        # 행이 하나도 없는 목록이 와서 조용히 0건이 됐음.
        form_body = (
            "TopSearchsCtg1=&TopSearch_MakeCmp=&TopSearch_CMP_NUM=0002"
            f"&TopSearchGubun=1&SearchPage=Y&TopSearchKey={query_enc}"
        )
        async with self.session.post(self.GOODS_URL, data=form_body, headers={
            **self._headers,
            "Content-Type": "application/x-www-form-urlencoded",
            "Referer": f"{self.BASE}/",
            "Origin": self.BASE,
        }) as resp:
            goods_html = await resp.text(encoding="cp949", errors="ignore")
            if resp.status != 200:
                raise RuntimeError(f"'{self.site_name}' 검색 요청 실패 (HTTP {resp.status})")
        if "Login/Login.asp?reURL" in goods_html:
            raise LoginError(f"'{self.site_name}' 로그인 세션이 유지되지 않아 검색이 로그인 페이지로 이동했습니다")

        params = {
            "ctg": "", "cmp": "",
            "TopSearchKey": query_enc,
            "TopSearchGubun": "1",
            "TopSearch_MakeCmp": "",
            "TopSearch_CMP_NUM": "0002",
            "pdnum": "", "TopSearchsCtg1": "",
        }
        search_url = f"{self.SEARCH_URL}?{'&'.join(f'{k}={v}' for k, v in params.items())}"

        async with self.session.get(search_url, headers={
            **self._headers, "Referer": self.GOODS_URL,
        }) as resp:
            html = await resp.text(encoding="cp949", errors="ignore")
            if resp.status != 200:
                raise RuntimeError(f"'{self.site_name}' 검색 요청 실패 (HTTP {resp.status})")

        # 비로그인 세션이면 목록 대신 로그인 페이지로 보내는 스크립트만 옴(v3.8 확인):
        # top.location.replace('/Login/Login.asp?reURL=/Goods/Goods_List.asp?...')
        if "Login/Login.asp?reURL" in html:
            raise LoginError(f"'{self.site_name}' 로그인 세션이 유지되지 않아 검색이 로그인 페이지로 이동했습니다")

        soup = BeautifulSoup(html, "html.parser")
        products = []

        # 상품 행: <tr id="GoodsTR" ... onclick="...iPageGo('GoodsView', '/Goods/Goods_View.asp?Key=XXXX&cmp=');">
        for row in soup.select('tr[id="GoodsTR"]')[:max_results * 3]:
            try:
                name_el = row.select_one("a.list")
                if not name_el:
                    continue
                name = self.clean_text(name_el.get_text())
                if not name:
                    continue

                # 규격/제조사: td.smart_nomal 2개 (1번째=규격, 2번째=제조사)
                nomal_tds = row.select("td.smart_nomal")
                spec = self.clean_text(nomal_tds[0].get_text()) if len(nomal_tds) > 0 else ""
                maker = self.clean_text(nomal_tds[1].get_text()) if len(nomal_tds) > 1 else ""

                # 공급가: td.smart_money2
                price_el = row.select_one("td.smart_money2")
                price = self.extract_price(price_el.get_text()) if price_el else 0
                if price <= 0:
                    continue

                # 상세 페이지 Key: onclick 속성에서 추출 (href는 javascript:void(0))
                onclick = row.get("onclick", "")
                m = re.search(r"Key=([A-Za-z0-9]+)", onclick)
                prod_url = f"{self.BASE}/Goods/Goods_View.asp?Key={m.group(1)}&cmp=" if m else search_url

                # 이미지 (v9.0): "../FileFolder/..."처럼 목록 페이지 기준 상대 주소도 있을 수
                # 있어 페이지 주소로 urljoin. 플레이스홀더(no36.gif)는 abs_img_url이 거름.
                img_url = self.first_img_url(row, search_url)
                # v10.1: 목록의 /FileFolder/Product_smartpharm/... 이미지는 사이트에서도 404
                # (브라우저는 NoImage()로 no36.gif 표시), 같은 파일이 아로파몰(같은 플랫폼)
                # www.aropamall.co.kr/FileFolder/Product/... 에 있음(사용자 진단 파일 2건
                # 실측 200). 아로파몰 주소를 먼저, 원래 주소는 대체 후보로.
                img_alts = []
                m_img = re.search(r"/FileFolder/Product_smartpharm/(.+)$", img_url or "")
                if m_img:
                    img_url, img_alts = f"{self.AROPAMALL_IMG}{m_img.group(1)}", [img_url]
                self.note_img_sample(str(row), missing=not img_url)

                display_name = f"{name} ({spec})" if spec else name

                extra = {}
                if maker:
                    extra["제조사"] = maker

                products.append(Product(
                    name=display_name,
                    price=price,
                    unit_price=spec if spec else None,
                    url=prod_url,
                    site_name=self.site_name,
                    image_url=img_url,
                    image_alts=img_alts,
                    in_stock=not self.soldout_mark(row),  # v11.4: 품절 표시 보조 판정
                    extra_info=extra,
                ))
            except Exception:
                continue

        products.sort(key=lambda p: p.price if p.price > 0 else 999999999)
        return products[:max_results]


class CupharmCrawler(BaseCrawler):
    """
    서울약사신협 (cupharm.kr) 전용 크롤러.

    Classic ASP 기반 발주 시스템.

    로그인 (확인됨): POST /member/login_chk.asp — 일반 form POST (AJAX 아님)
      - 필드: w14_user_id(사업자번호), w14_user_pwd
      - 실패 응답: alert('비밀번호가 일치하지 않습니다.') 스크립트 포함
      - 성공 응답: w14_user_cd 등 세션 정보 텍스트 + location.href 리다이렉트 스크립트
      - 비밀번호 암호화 여부(확인됨): Network 탭에서 w14_user_pwd 값이 입력한
        비밀번호 그대로 노출됨 — 평문 전송. crypto-js는 로드만 되고 로그인
        시 실제 사용되지 않음. 현재 코드(평문 전송)가 맞음, 추가 조치 불필요.
      - ⚠️ (구버전 정보, 더 이상 유효하지 않음) 한때 응답 페이지 인코딩이
        cp949(EUC-KR 상위호환)였으나, 2026-09 기준 UTF-8로 바뀐 것으로 확인됨
        — 검색 결과 상품명이 "슝猷⑥걸꼘..." 식으로 깨져 나오던 버그의 원인.
        cp949로 고정 디코딩하지 않고 _decode()에서 UTF-8을 우선 시도한 뒤
        실패 시에만 cp949로 폴백하도록 수정(v2.8).

    검색 (확인됨): GET /order/order_goods.asp?s_c11_med_nm={query}&s_w11_ven_cd=13528&...
      - 결과 행: <tr id="order_goods_N" onclick="fun_old_list('의약품코드', idx, '코드',
        'qty_id', 단가, 재고, ...)">
      - 단가/재고는 <td> 텍스트보다 onclick 파라미터가 더 안정적함
        (재고 0일 때 <td>가 숫자 대신 "재고조회" 팝업 아이콘으로 바뀌어 파싱 불가)
    """

    BASE       = "https://www.cupharm.kr"
    LOGIN_URL  = "https://www.cupharm.kr/member/login_chk.asp"
    SEARCH_URL = "https://www.cupharm.kr/order/order_goods.asp"

    ROW_RE = re.compile(
        r"fun_old_list\('(?P<medcd>\d+)',\d+,'\d+','[^']*',"
        r"(?P<price>\d+),(?P<stock>\d+),\d+,'[^']*','[^']*',"
        r"'[^']*','[^']*','[^']*','[^']*'\)"
    )

    @staticmethod
    def _decode(raw: bytes) -> str:
        # ⚠️ cupharm.kr 응답 인코딩이 cp949(EUC-KR)에서 UTF-8로 바뀐 것으로
        # 확인됨 (2026-09) — 검색 결과 상품명이 "슝猷⑥걸꼘..." 식으로 깨져
        # 나오던 버그의 원인. cp949로 고정 디코딩하지 않고 UTF-8을 먼저
        # 시도한 뒤(엄격 검증), 실패하면 예전 cp949 응답과의 호환을 위해
        # cp949로 폴백한다.
        try:
            return raw.decode("utf-8")
        except UnicodeDecodeError:
            return raw.decode("cp949", errors="ignore")

    async def login(self):
        username = self.credentials.get("username", "")
        if not username:
            return
        password = get_site_password(self.config)
        if not password:
            raise LoginError(password_missing_message(self.config, self.site_name))

        await self._ensure_session()

        async with self.session.get(f"{self.BASE}/main/main.asp", headers=self._headers) as resp:
            self._decode(await resp.read())

        login_data = {"w14_user_id": username, "w14_user_pwd": password}
        async with self.session.post(
            self.LOGIN_URL, data=login_data,
            headers={
                **self._headers,
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                "Referer": f"{self.BASE}/main/main.asp",
                "Origin":  self.BASE,
            },
        ) as resp:
            body = self._decode(await resp.read())

        if "일치하지" in body or "w14_user_cd" not in body:
            raise LoginError(f"'{self.site_name}' 로그인 실패: 아이디/비밀번호 확인 필요")
        self.logged_in = True

    async def verify_login(self) -> bool:
        return self.logged_in

    @staticmethod
    def _like_query(query: str) -> str:
        """검색어 → 사이트 검색어 (v12.1). cupharm.kr은 상품명 부분일치(SQL LIKE)라
        "아로나민 골드"·"비타민 C"·"타이레놀500"은 0건, "아로나민%골드"·"타이레놀%500"은
        정상(2026-12 실측). 공백·구분 기호와 한글↔숫자 경계를 % 와일드카드로 바꾼다."""
        q = re.sub(r"[\s\-./·,]+", "%", query.strip())
        q = re.sub(r"(?<=[가-힣])(?=\d)|(?<=\d)(?=[가-힣])", "%", q)
        return re.sub(r"%+", "%", q).strip("%") or query.strip()

    async def search(self, query: str, max_results: int = 10) -> list:
        await self._ensure_session()

        params = {
            "s_c11_med_nm":   self._like_query(query),
            "s_w11_mk_ven_nm": "",
            "s_w11_med_cd":   "",
            "s_w11_ven_cd":   "13528",
            "page":           "1",
            "s_w12_flag":     "P",
            "search_flg":     "ok",
            "s_w14_med_down": " ",
            "w14_user_type":  "1",
            "search_type":    "2",
        }
        search_url = f"{self.SEARCH_URL}?{'&'.join(f'{k}={quote(str(v))}' for k, v in params.items())}"

        async with self.session.get(search_url, headers={**self._headers, "Referer": self.BASE}) as resp:
            html = self._decode(await resp.read())

        # 세션이 없으면 HTTP 200 + alert('로그인이 필요합니다')만 옴 (v12.1 — 예전엔 "0건"으로 보였음)
        if "로그인이 필요" in html and "fun_old_list" not in html:
            raise LoginError(f"'{self.site_name}' 로그인 세션이 끊겼습니다 — 다시 검색하거나 로그인 테스트를 해보세요")

        soup = BeautifulSoup(html, "html.parser")
        products = []

        for tr in soup.select("tr[id^=order_goods_]"):
            try:
                m = self.ROW_RE.search(tr.get("onclick", ""))
                if not m:
                    continue
                tds = tr.find_all("td")
                if len(tds) < 3:
                    continue

                maker = self.clean_text(tds[0].get_text())
                name = self.clean_text(tds[1].get_text())
                if not name:
                    continue
                insurance_code = self.clean_text(tds[2].get_text())

                price = int(m.group("price"))
                stock = int(m.group("stock"))

                # 이미지 (v9.0): 목록 행 구조상 이미지 칸은 미확인 — 행에 img가 있으면 사용,
                # 없으면 진단 파일의 행 샘플로 구조 확인 후 보완
                img_url = self.first_img_url(tr, search_url)
                self.note_img_sample(str(tr), missing=not img_url)

                extra = {"제조사": maker} if maker else {}
                if insurance_code:
                    extra["보험코드"] = insurance_code

                products.append(Product(
                    name=name,
                    price=price,
                    unit_price=None,
                    url=search_url,
                    site_name=self.site_name,
                    image_url=img_url,
                    in_stock=stock > 0,
                    extra_info=extra,
                ))
            except Exception:
                continue

        products.sort(key=lambda p: p.price if p.price > 0 else 999999999)
        return products[:max_results]


class DaewoongTheShopCrawler(BaseCrawler):
    """
    대웅더샵 (the.shop.co.kr) 전용 크롤러.

    Next.js SSR 기반 발주 사이트.

    로그인 (2026-09 DevTools 캡처로 일부 확인): POST
      https://www.shop.co.kr/front/api/auth/mimsLogin
      (기존 추정이던 front/front/api/auth/login은 오류 — 실제 엔드포인트명은
      mimsLogin)
      - Content-Type: application/json; charset=UTF-8 (JSON 바디 확인됨)
      - 필드명 확인됨(Payload 탭 캡처): {identifier, password, clientIP,
        redirectUrl}. userId/userPwd 추정은 틀렸음.
        - identifier/password: 평문 아이디/비밀번호
        - clientIP: 클라이언트(브라우저)의 공인 IP 평문. redirectUrl 값이
          ".../user/mapping/get_secure_check"인 것과 합쳐보면 IP 기반 보안
          체크(화이트리스트 등)를 하는 사이트일 가능성 있음 — 실제 IP가
          아니어도 로그인이 되는지 아직 미확인. 아래 구현은 외부 IP 조회
          서비스(ipify)로 크롤러 실행 PC의 공인 IP를 가져와 채움.
        - redirectUrl: 캡처된 값 그대로 고정값 사용
      - 로그인 응답 확인됨:
        - 성공: {"data": "https://mims-account.shop.co.kr/login/direct?
          ot=<원타임토큰>&sv=TS"}. 세션 쿠키를 바로 안 주고 SSO 리다이렉트
          URL을 돌려줌.
        - 실패: {"code": "FAIL", "message": "아이디 또는 비밀번호를 잘못
          입력했습니다."}
      - 로그인 도메인(www.shop.co.kr)과 서비스 도메인(the.shop.co.kr)이 달라
        `.shop.co.kr` 상위 도메인 쿠키로 세션을 공유하는 SSO 구조로 추정.
      - 요청 헤더에 X-Requested-With: XMLHttpRequest, Referer:
        https://www.shop.co.kr/front/intro/login 포함 확인.
      - ⚠️ mims-account.shop.co.kr/login/direct?ot=...&sv=TS 는 "중간 페이지"가
        아니라 완전히 클라이언트 렌더링되는 Next.js SPA 셸임을 확인(정적
        export라 서버가 보내는 HTML에는 ot/sv 값도 리다이렉트 정보도 전혀
        없음 — __NEXT_DATA__의 query가 항상 빈 객체). 이 URL을 단순 GET만
        해서는(meta refresh나 JS 리다이렉트를 찾으려 해도) 아무 일도 일어나지
        않음 — 실제 로그인 완료는 이 페이지의 JS 번들이 브라우저에서 호출하는
        별도 REST API로 이루어짐. 해당 JS 청크(/_next/static/chunks/pages/
        login/direct-*.js 및 공유 청크)를 직접 받아 역공학한 결과, 실제로
        호출되는 API는:
          GET https://mims-account.shop.co.kr/apis/auth/login/direct?ot=<토큰>
        - 실패(무효 토큰으로 직접 확인됨): HTTP 400,
          {"data":"fail","errorMessage":"...","errorCode":"A206",...}
        - 성공(JS 소스상 확인): 원본 JSON {"data": {loginInfo,
          isServiceMapCompleted, redirectURLWithStNMk, ...}, "timestamp": ...}.
          ⚠️ 사이트 JS의 HTTP 헬퍼(axios 래퍼)가 이를 {responseData: data,
          timeStamp: timestamp}로 감싸서 쓰기 때문에 JS 코드에는
          `responseData.redirectURLWithStNMk`로 보이지만, 원본 응답의 키는
          `data`임. v3.5~3.7은 원본에서 responseData를 찾아 최종 URL을 항상
          못 찾았고, 그 결과 세션이 완성되지 않아 실계정도 "로그인 실패.
          ID/비밀번호를 확인하세요."로 떴음(v3.8에서 수정).
          isServiceMapCompleted가 false면 브라우저도 "서비스를 추가해주세요"
          알럿만 띄우고 이동하지 않음. 브라우저는 redirectURLWithStNMk로
          location.replace — 이 주소는 mimsLogin에 넘긴 get_secure_check를
          거쳐 the.shop.co.kr로 이어짐.
      - 로그인 상태 판정(v3.8 확인): the.shop.co.kr는 비로그인 요청을 307로
        https://www.shop.co.kr/login/logout.do 로 보냄 → 홈을 GET해 the.shop.
        co.kr에 머무르는지로 판정(기존 "쿠키 개수" 판정은 신뢰 불가).

    검색 (v7.4, 사용자 진단 파일 + 사이트 JS 역공학으로 확인):
      - /contents/search 페이지는 Next.js Pages Router(__NEXT_DATA__, pages/
        contents/search 청크)이고, SSR HTML에는 카테고리·배너·회원정보만 있고
        상품 목록 자리엔 로딩 아이콘뿐 — 목록은 브라우저가 페이지 로드 후 별도
        API로 불러옴. (v4.1의 "App Router RSC 페이로드" 추정과 HTML 파싱은 이
        구조에선 항상 0건이었음.)
      - API: POST https://sonic-feapi.shop.co.kr/userfe/api/v1/userfe/main/search/groups
        (사이트 axios 클라이언트 "user-csr", baseURL .../userfe/api/v1)
        - 인증: 요청 인터셉터가 userAccessToken 쿠키(JWT)를 읽어
          Authorization: Bearer <토큰>, Accept: application/json 으로 보냄.
          토큰 없거나 무효면 HTTP 401 {"code":"401","message":"Full
          authentication is required..."} (실측).
        - JSON 본문(값은 쿼리스트링 왕복을 거쳐 전부 문자열): pageNum,
          pageRowSize=10, searchKey=all, searchVal=encodeURIComponent(검색어)
          — 인코딩된 문자열 그대로, orderBy=saleCnt(기본 "판매순"),
          orderOpt=DESC, reSrchFlag=false, atcCode/ctgCd/selSellerCds="",
          mallType=5, reSearchVal="", ez3plYn=N, whlsCntrYn=N
        - 응답: {"data": [그룹...]}; 그룹: groupSeq, groupNm, groupNmRemark,
          grpYn, mafcNm(제조사), bohPrice(약가), imgPath, goodsMasterList[];
          품목: goodsMasterCd, goodsNm, goodsNmRemark, goodsStnd(규격),
          goodsUnit, goodsUnitRemark, lastPrice(가격), soldOutYn, vcServiceYn,
          imgPath. 화면은 soldOutYn=Y 이거나 vcServiceYn≠Y면 "품절" 표시.
        - 이미지: https://img.shop.co.kr/upload/product/<imgPath>
        - 페이지당 10그룹(무한 스크롤로 pageNum 증가)
    """

    BASE          = "https://the.shop.co.kr"
    LOGIN_BASE    = "https://www.shop.co.kr"
    LOGIN_URL     = "https://www.shop.co.kr/front/api/auth/mimsLogin"
    SEARCH_URL    = "https://the.shop.co.kr/contents/search"
    SEARCH_API_URL = "https://sonic-feapi.shop.co.kr/userfe/api/v1/userfe/main/search/groups"
    IMG_BASE      = "https://img.shop.co.kr/upload/product/"
    PAGE_SIZE     = 10
    MAX_PAGES     = 3
    REDIRECT_URL  = "https://www.shop.co.kr/front/api/theshop/user/mapping/get_secure_check"
    TOKEN_API_URL = "https://mims-account.shop.co.kr/apis/auth/login/direct"
    IP_ECHO_URL   = "https://api.ipify.org?format=json"

    async def _get_client_ip(self) -> str:
        try:
            async with self.session.get(self.IP_ECHO_URL, timeout=aiohttp.ClientTimeout(total=5)) as r:
                data = await r.json(content_type=None)
                return data.get("ip", "")
        except Exception:
            return ""

    async def login(self):
        username = self.credentials.get("username", "")
        if not username:
            return
        password = get_site_password(self.config)
        if not password:
            raise LoginError(password_missing_message(self.config, self.site_name))

        await self._ensure_session()

        client_ip = await self._get_client_ip()
        login_data = {
            "identifier": username,
            "password": password,
            "clientIP": client_ip,
            "redirectUrl": self.REDIRECT_URL,
        }
        async with self.session.post(
            self.LOGIN_URL, json=login_data,
            headers={
                **self._headers,
                "Referer": f"{self.LOGIN_BASE}/front/intro/login",
                "Origin": self.LOGIN_BASE,
                "X-Requested-With": "XMLHttpRequest",
            },
        ) as resp:
            resp_json = await resp.json(content_type=None)

        # 실패: {"code": "FAIL", "message": "아이디 또는 비밀번호를 잘못..."}
        # 성공: 세션 쿠키를 바로 주지 않고 SSO 리다이렉트 URL을 data
        #       필드로 반환함 (mims-account.shop.co.kr/login/direct?ot=...).
        if isinstance(resp_json, dict) and resp_json.get("code") == "FAIL":
            # 존재하지 않는 아이디 등은 message 없이 {"code":"FAIL"}만 옴
            msg = resp_json.get("message") or "ID/비밀번호를 확인하세요."
            raise LoginError(f"'{self.site_name}' 로그인 실패: {msg}")

        sso_url = resp_json.get("data") if isinstance(resp_json, dict) else None
        if not sso_url or not str(sso_url).startswith("http"):
            raise LoginError(f"'{self.site_name}' 로그인 실패. ID/비밀번호를 확인하세요.")

        # mims-account.shop.co.kr/login/direct?ot=...&sv=TS 는 정적 export된
        # Next.js SPA 셸이라 서버 HTML에 리다이렉트 정보가 없음. 실제 로그인
        # 완료는 이 페이지의 JS가 호출하는 REST API
        # (GET .../apis/auth/login/direct?ot=<토큰>)로 이루어지므로 그 API를
        # 직접 호출하고, 성공 시 반환되는 redirectURLWithStNMk를 GET해 최종
        # the.shop.co.kr 세션 쿠키를 받는다.
        parsed = urlparse(str(sso_url))
        ot_token = (parse_qs(parsed.query).get("ot") or [""])[0]
        if not ot_token:
            raise LoginError(f"'{self.site_name}' 로그인 실패: SSO 응답에 토큰(ot)이 없습니다 ({sso_url})")

        async with self.session.get(
            self.TOKEN_API_URL, params={"ot": ot_token},
            headers={**self._headers, "Referer": str(sso_url), "Accept": "application/json"},
        ) as token_resp:
            token_status = token_resp.status
            token_json = await token_resp.json(content_type=None)

        if not isinstance(token_json, dict):
            raise LoginError(f"'{self.site_name}' 로그인 실패: SSO 토큰 확인 응답이 올바르지 않습니다 (HTTP {token_status})")
        if token_json.get("errorMessage"):
            raise LoginError(f"'{self.site_name}' 로그인 실패: {token_json['errorMessage']}")

        # 사이트 JS의 HTTP 헬퍼는 응답을 {responseData: <원본의 data>}로 감싸서
        # 쓰기 때문에, 원본 API JSON에서는 "data" 키를 읽어야 함
        sso_data = token_json.get("data")
        if not isinstance(sso_data, dict):
            raise LoginError(f"'{self.site_name}' 로그인 실패: SSO 토큰 확인 응답에 data가 없습니다 (HTTP {token_status})")
        if sso_data.get("isServiceMapCompleted") is False:
            raise LoginError(f"'{self.site_name}' 계정에 더샵 서비스가 연결되어 있지 않습니다 — 사이트에서 서비스 추가 필요")
        final_redirect = sso_data.get("redirectURLWithStNMk")
        if not final_redirect:
            raise LoginError(f"'{self.site_name}' 로그인 실패: SSO 최종 이동 주소(redirectURLWithStNMk)가 없습니다")

        async with self.session.get(final_redirect, headers=self._headers) as final_resp:
            await final_resp.read()
            landed = str(final_resp.url)

        if not await self.verify_login():
            raise LoginError(f"'{self.site_name}' 로그인 실패: SSO 완료 후에도 더샵 세션이 생성되지 않았습니다 (최종 위치: {landed})")
        self.logged_in = True

    async def verify_login(self) -> bool:
        # the.shop.co.kr는 비로그인 요청을 307로 www.shop.co.kr/login/logout.do에
        # 보냄(v3.8 확인) — 홈에 그대로 머무르면 로그인 상태
        await self._ensure_session()
        async with self.session.get(f"{self.BASE}/", headers=self._headers) as resp:
            await resp.read()
            return str(resp.url).startswith(self.BASE)

    def _access_token(self) -> str:
        for cookie in self.session.cookie_jar:
            if cookie.key == "userAccessToken" and cookie.value:
                return cookie.value
        return ""

    async def _fetch_groups(self, token: str, query: str, page: int) -> list:
        body = {
            "pageNum": str(page), "pageRowSize": str(self.PAGE_SIZE),
            "searchKey": "all", "searchVal": quote(query, safe="!*'()-_.~"),
            "orderBy": "saleCnt", "orderOpt": "DESC", "reSrchFlag": "false",
            "atcCode": "", "ctgCd": "", "selSellerCds": "", "mallType": "5",
            "reSearchVal": "", "ez3plYn": "N", "whlsCntrYn": "N",
        }
        async with self.session.post(self.SEARCH_API_URL, json=body, headers={
            **self._headers,
            "Authorization": f"Bearer {token}",
            "Accept": "application/json",
            "Origin": self.BASE,
            "Referer": f"{self.BASE}/",
        }) as resp:
            status = resp.status
            text = await resp.text()
        if status == 401:
            raise LoginError(f"'{self.site_name}' 검색 API 인증 실패(토큰 만료) — 다시 검색하거나 로그인 정보를 확인하세요")
        try:
            data = json.loads(text)
        except ValueError:
            path = self.save_debug("검색API", text, ext="txt")
            raise RuntimeError(f"'{self.site_name}' 검색 응답을 해석할 수 없습니다 (HTTP {status}) — 진단 파일: {path}")
        if not isinstance(data, dict) or (data.get("errType") and not data.get("data")):
            msg = data.get("errMsg") if isinstance(data, dict) else None
            path = self.save_debug("검색API", text, ext="json")
            raise RuntimeError(f"'{self.site_name}' 검색 오류: {msg or f'HTTP {status}'} — 진단 파일: {path}")
        groups = data.get("data") or []
        return groups if isinstance(groups, list) else []

    async def search(self, query: str, max_results: int = 10) -> list:
        await self._ensure_session()
        token = self._access_token()
        if not token:
            raise LoginError(f"'{self.site_name}' 로그인 토큰(userAccessToken)이 없습니다 — 로그인 정보를 확인하세요")

        groups = []
        for page in range(1, self.MAX_PAGES + 1):
            page_groups = await self._fetch_groups(token, query, page)
            groups.extend(page_groups)
            if len(page_groups) < self.PAGE_SIZE or len(groups) >= max_results * 3:
                break

        search_url = f"{self.SEARCH_URL}?searchKey=all&searchVal={quote(query)}"
        products, seen = [], set()
        for group in groups:
            if not isinstance(group, dict):
                continue
            group_name = self.clean_text(group.get("groupNm") or "")
            maker = self.clean_text(group.get("mafcNm") or "")
            for master in group.get("goodsMasterList") or []:
                try:
                    code = master.get("goodsMasterCd") or ""
                    if code and code in seen:
                        continue
                    seen.add(code)
                    base_name = self.clean_text(master.get("goodsNm") or group_name)
                    remark = self.clean_text(master.get("goodsNmRemark") or "")
                    stnd = self.clean_text(master.get("goodsStnd") or "")
                    unit = self.clean_text(f"{master.get('goodsUnit') or ''}{master.get('goodsUnitRemark') or ''}")
                    name = " ".join(x for x in (f"{base_name}{remark}", stnd, unit) if x)
                    price = self.extract_price(str(master.get("lastPrice") or "").split(".")[0])
                    if not name:
                        continue
                    soldout = master.get("soldOutYn") == "Y" or master.get("vcServiceYn") != "Y"
                    img = master.get("imgPath") or group.get("imgPath") or ""
                    img_url = img if img.startswith("http") else (self.IMG_BASE + img.lstrip("/") if img else None)
                    extra = {"제조사": maker} if maker else {}
                    if group.get("bohPrice"):
                        extra["약가"] = f"₩{self.extract_price(str(group['bohPrice']).split('.')[0]):,}"
                    products.append(Product(
                        name=name, price=price,
                        unit_price=" ".join(x for x in (stnd, unit) if x) or None,
                        url=f"{search_url}&goodsMasterCd={quote(code)}" if code else search_url,
                        site_name=self.site_name, image_url=img_url,
                        in_stock=(not soldout) and price > 0, extra_info=extra,
                    ))
                except Exception:
                    continue

        products.sort(key=lambda p: p.price if p.price > 0 else 999999999)
        return products[:max_results]

class DapMallCrawler(BaseCrawler):
    """
    동아DAPmall (dapmall.com) 전용 크롤러.

    로그인 URL/필드명은 실제 DevTools 캡쳐로 검증됨 (2026-09-21).
    비밀번호는 평문 form-urlencoded로 전송됨 (클라이언트측 암호화 없음).
    성공: 302 + Location이 /auth/login이 아님. 실패(ID/PW 불일치): 200
    + 로그인 폼 페이지 재렌더링("아이디 또는 패스워드가 일치하지 않습니다.")
    — 둘 다 실캡쳐로 확인됨.

    검색 요청(GET /prod/search-list/?keywordType=ALL&keyword=...&keywordMktSeq=)과
    결과 상품 li 구조(상품명/가격 셀렉터)는 실제 캡쳐로 검증됨 (2026-09-21).
    keywordMktSeq는 빈 값으로도 정상 동작 확인. 상품 클릭 시 페이지 이동이
    아니라 POST /prod/detail/{pid}로 JSON을 받아 팝업 렌더링하는 방식임을
    확인 — 브라우저로 바로 열 수 있는 GET 상세페이지가 없어 prod_url은
    검색결과 페이지 URL로 대체. 이제 로그인·검색·파싱 전 항목 검증 완료.
    """

    BASE       = "https://www.dapmall.com"
    LOGIN_URL  = "https://www.dapmall.com/auth/login"
    SEARCH_URL = "https://www.dapmall.com/prod/search-list/"

    async def login(self):
        username = self.credentials.get("username", "")
        if not username:
            return
        password = get_site_password(self.config)
        if not password:
            raise LoginError(password_missing_message(self.config, self.site_name))

        await self._ensure_session()

        login_data = {
            "redirectUrl": "",
            "siteId": "donga",
            "userId": username,
            "userPw": password,
            "isSaveYn": "true",
            "_isSaveYn": "on",
        }
        async with self.session.post(
            f"{self.LOGIN_URL}?_SITE_ID=donga", data=login_data,
            allow_redirects=False,
            headers={
                **self._headers,
                "Content-Type": "application/x-www-form-urlencoded",
                "Referer": f"{self.LOGIN_URL}?_SITE_ID=donga",
                "Origin": self.BASE,
            },
        ) as resp:
            location = resp.headers.get("Location", "")
            login_ok = resp.status in (302, 303) and "/auth/login" not in location

        if not login_ok:
            raise LoginError(f"'{self.site_name}' 로그인 실패. ID/비밀번호를 확인하세요.")
        self.logged_in = True

    async def verify_login(self) -> bool:
        await self._ensure_session()
        return len(self.session.cookie_jar.filter_cookies(YarlURL(self.BASE))) > 0

    async def search(self, query: str, max_results: int = 10) -> list:
        await self._ensure_session()

        search_url = f"{self.SEARCH_URL}?keywordType=ALL&keyword={quote(query)}&keywordMktSeq="
        async with self.session.get(search_url, headers={
            **self._headers, "Referer": search_url,
        }) as resp:
            html = await resp.text()

        soup = BeautifulSoup(html, "html.parser")
        products = []

        # 상품 li 구조는 실제 응답으로 검증됨 (2026-09-21). 상품 클릭 시
        # 페이지 이동 없이 POST /prod/detail/{pid}로 JSON을 받아 팝업
        # 렌더링하는 방식이라(브라우저로 바로 열 수 있는 GET 상세페이지가
        # 없음) prod_url은 검색결과 페이지 URL로 대체.
        for item in soup.select("li[data-pid]")[:max_results * 3]:
            try:
                name_el = item.select_one(".prod_name")
                price_el = item.select_one(".price .selling strong")
                if not (name_el and price_el):
                    continue
                name = self.clean_text(name_el.get_text())
                price = self.extract_price(price_el.get_text())
                if not name or price <= 0:
                    continue
                prod_url = search_url
                img_el = item.select_one("img")
                img_src = img_el.get("src", "") if img_el else ""
                img_url = self.full_url(img_src) if img_src else None
                qty_el = item.select_one("input.quantity")
                stock_qty = qty_el.get("data-stockqty", "") if qty_el else ""
                in_stock = self.stock_in(stock_qty) and not self.soldout_mark(item)
                products.append(Product(
                    name=name, price=price, unit_price=None,
                    url=prod_url, site_name=self.site_name, image_url=img_url, in_stock=in_stock,
                ))
            except Exception:
                continue

        products.sort(key=lambda p: p.price if p.price > 0 else 999999999)
        return products[:max_results]


class KDShopCrawler(BaseCrawler):
    """
    광동몰 (kdshop.co.kr) 전용 크롤러 — 광동제약 운영 약국전용 폐쇄몰 (v7.1).

    로그인 (실계정 DevTools 캡처로 확인): POST /member/login_act.do — 일반 form POST
      - 페이지 JS(validSubmit)가 비밀번호를 pw → xpw로 옮기고 pw는 비운 채 hidden
        iframe(frmProc)으로 제출. 필드: mode(빈값=회원), xpw, redirect, snsType,
        snsId, email, id, emailYn=Y, pw(빈값), isSaveId. 평문 전송.
      - 로그인 화면에 Google reCAPTCHA가 있지만 클라이언트 검사(checkRecaptcha)뿐,
        실제 제출 payload에 g-recaptcha-response가 없음 → 서버는 검증하지 않음.
      - 성공: HTTP 200, 본문 <script>parent.location.href='/main/index.do';</script>,
        Set-Cookie MEMBER_TOKEN(JWT — 비로그인 상태에선 빈 값으로 발급됨), SVID(아이디).
      - 실패 응답 형식은 미확인 — alert 문구가 있으면 그대로 표시.

    검색 (확인됨): GET /goods/category.do?stype=all&sword={query}&...
      - 비로그인 세션이면 302(로그인 페이지로) → 세션 없음 오류로 표시.
      - 상품: li.item[gno] 안의 input#gName{gno}(상품명), input#gPrice{gno}(가격),
        div.summary("제조사 <span class=line> (규격)"), input#gImgFullpath{gno}(이미지).
      - 목록에는 재고가 없어 상세 GET /goods/list_detail.do?gno={gno}&... 의 업체별 행
        tr[data-goodsno](data-stock, th #dealerName)로 재고·공급업체를 확인.
    """

    BASE        = "https://kdshop.co.kr"
    LOGIN_PAGE  = "https://kdshop.co.kr/member/login.do"
    LOGIN_URL   = "https://kdshop.co.kr/member/login_act.do"
    SEARCH_URL  = "https://kdshop.co.kr/goods/category.do"
    DETAIL_URL  = "https://kdshop.co.kr/goods/list_detail.do"

    def _fix_img(self, url):
        """(이미지 주소, 대체 후보) — v10.1, 사용자 진단 파일('쏠라') 실측:
        - 이미지 없는 상품은 ".../goods/small/527869"처럼 파일명 없이 상품번호로 끝남
          (CloudFront 403, 사이트도 onerror로 no_145.gif 표시) → 주소 없음
        - CloudFront(d2vo4q2nx9xc96.cloudfront.net)가 403인 이미지도 같은 경로를
          kdshop.co.kr 원본 서버에서 받으면 200 → 원본 주소를 대체 후보로"""
        if not url or "." not in url.rstrip("/").rsplit("/", 1)[-1]:
            return None, []
        u = urlparse(url)
        if u.netloc.endswith("cloudfront.net"):
            return url, [f"{self.BASE}{u.path}"]
        return url, []

    def _member_token(self) -> str:
        for c in self.session.cookie_jar:
            if c.key == "MEMBER_TOKEN":
                return c.value
        return ""

    async def login(self):
        username = self.credentials.get("username", "")
        if not username:
            return
        password = get_site_password(self.config)
        if not password:
            raise LoginError(password_missing_message(self.config, self.site_name))

        await self._ensure_session()
        async with self.session.get(self.LOGIN_PAGE) as resp:
            await resp.text()

        data = {
            "mode": "", "xpw": password, "redirect": "", "snsType": "", "snsId": "",
            "email": "", "id": username, "emailYn": "Y", "pw": "", "isSaveId": "T",
        }
        async with self.session.post(
            self.LOGIN_URL, data=data,
            headers={**self._headers, "Referer": self.LOGIN_PAGE, "Origin": self.BASE},
        ) as resp:
            status = resp.status
            body = await resp.text()

        alert = self.extract_alert(body)
        if alert:
            raise LoginError(f"'{self.site_name}' 로그인 실패: {alert}")
        if status != 200 or not self._member_token():
            path = self.save_debug("login", body)
            raise LoginError(f"'{self.site_name}' 로그인 실패 (HTTP {status}) — 진단 파일: {path}")
        self.logged_in = True

    async def verify_login(self) -> bool:
        return self.logged_in

    async def _fetch_stock(self, gno: str, sem: asyncio.Semaphore):
        """상세 패널에서 업체별 재고 조회 → (재고있음 여부, 공급업체명). 실패 시 None."""
        url = f"{self.DETAIL_URL}?gno={gno}&cosdno=0&fdealerno=0&contractChk="
        try:
            async with sem:
                async with self.session.get(url, headers={**self._headers, "Referer": self.SEARCH_URL}) as resp:
                    if resp.status != 200:
                        return None
                    html = await resp.text()
            rows = BeautifulSoup(html, "html.parser").select("tr[data-goodsno]")
            if not rows:
                return None
            stocks = []
            for tr in rows:
                dealer_el = tr.select_one("#dealerName")
                # v11.4: "0.00"·"1,200" 형식도 정수로 (예전엔 int() 실패 → 조회 실패 → 재고 있음 처리)
                st_raw = str(tr.get("data-stock") or "0").replace(",", "")
                m = re.search(r"-?\d+(?:\.\d+)?", st_raw)
                stocks.append((int(float(m.group())) if m else 0,
                               self.clean_text(dealer_el.get_text()) if dealer_el else ""))
            best = max(stocks, key=lambda s: s[0])
            return best[0] > 0, best[1]
        except Exception:
            return None

    async def search(self, query: str, max_results: int = 10) -> list:
        await self._ensure_session()
        search_url = (f"{self.SEARCH_URL}?stype=all&sword={quote(query)}"
                      f"&keywordLinkurl=&keywordIdx=&eventidx=12701")
        async with self.session.get(search_url, allow_redirects=False,
                                    headers={**self._headers, "Referer": f"{self.BASE}/main/index.do"}) as resp:
            if resp.status in (301, 302, 303, 307):
                raise LoginError(f"'{self.site_name}' 로그인 세션 없음 (검색 페이지가 로그인 화면으로 이동)")
            if resp.status != 200:
                raise RuntimeError(f"'{self.site_name}' 검색 실패: HTTP {resp.status}")
            html = await resp.text()

        soup = BeautifulSoup(html, "html.parser")
        items = soup.select("li.item[gno]")
        products = []
        for li in items:
            try:
                gno = li.get("gno", "")
                name_el = li.select_one(f"#gName{gno}")
                price_el = li.select_one(f"#gPrice{gno}")
                name = self.clean_text(name_el.get("value", "")) if name_el else ""
                price = self.extract_price(price_el.get("value", "")) if price_el else 0
                if not price:
                    strong = li.select_one(".price strong")
                    price = self.extract_price(strong.get_text()) if strong else 0
                if not name or price <= 0:
                    continue
                extra = {}
                summary = li.select_one("div.summary")
                if summary:
                    parts = [t.strip() for t in summary.get_text("|").split("|") if t.strip()]
                    if parts:
                        extra["제조사"] = parts[0]
                    if len(parts) > 1:
                        extra["규격"] = " ".join(parts[1:])
                # 이미지 (v9.0): input#gImgFullpath는 사이트 JS상 분석 태그용 값(imgPath +
                # "/" + IMG, 이미지 없으면 "imgPath/"로 끝남)이라 상대 경로·빈 경로일 수
                # 있음. 화면에 보이는 썸네일 img를 먼저 쓰고, 없을 때만 hidden 값 사용.
                img_url = self.first_img_url(li, search_url)
                hidden = li.select_one(f"#gImgFullpath{gno}")
                if not img_url and hidden:
                    img_url = self.abs_img_url(hidden.get("value"), search_url)
                img_url, img_alts = self._fix_img(img_url)
                self.note_img_sample(str(li), missing=not img_url)
                products.append(Product(
                    name=name, price=price, unit_price=None, url=search_url,
                    site_name=self.site_name,
                    image_url=img_url,
                    image_alts=img_alts,
                    extra_info={**extra, "gno": gno},
                ))
            except Exception:
                continue

        if not products:
            if not items:
                self.save_debug("search", html)  # 결과 0건 또는 구조 변경 — 분석용
            return []

        products.sort(key=lambda p: p.price)
        products = products[:max_results]

        sem = asyncio.Semaphore(5)
        stocks = await asyncio.gather(*[self._fetch_stock(p.extra_info["gno"], sem) for p in products])
        for p, st in zip(products, stocks):
            p.extra_info.pop("gno", None)
            if st is not None:
                p.in_stock = st[0]
                if st[1]:
                    p.extra_info["공급업체"] = st[1]
        return products


class DspMallCrawler(BaseCrawler):
    """
    동성몰 (dspmall.kr) 전용 크롤러. — v7.2에서 추가.

    NHN Commerce(구 고도몰5, 'moment' 스킨) 기반 B2B 발주 쇼핑몰.
    로그인하지 않으면 모든 상품/검색 페이지가 /intro/member.php(로그인 폼)로
    리다이렉트된다.

    로그인 (공개 로그인 폼 HTML/JS로 확인됨):
      - 폼: <form id="formLogin" method="post" action="/member/login_ps.php">
      - 제출은 JS가 가로채 AJAX로 POST /member/login_ps.php 전송
        (필드: loginId, loginPwd, returnUrl=/, saveId, mode=login)
      - 비밀번호 평문 전송(클라이언트측 암호화 없음 — 폼에 그대로 serialize)
      - 응답(JSON):
          실패 → {code, message, url} (message 예: "아이디, 비밀번호가
                 일치하지 않습니다. 다시 입력해 주세요.")
          성공 → code/message 없음(출석 체크 msg 문자열 등) + 세션 쿠키 설정
      - 로그인 성공 쿠키: GD5SESSID (도메인 dspmall.kr)

    검색 (실계정 DevTools 캡쳐로 확인됨, '정로환' 검색):
      - GET /goods/goods_search.php?keyword={query} → 200
        (브라우저는 adUrl/recentCount도 붙이지만 고도몰5 검색엔 keyword만 필수)
      - 비로그인 시 location.replace(".../intro/member.php?returnUrl=...")만
        담긴 빈 셸을 반환(확인됨) → "로그인 필요"로 처리한다.
      - 상품 1개 = <li> > div.item_cont
          div.item_photo_box a[href="../goods/goods_view.php?goodsNo=..."]
            img.gd_image_lazy — src는 1x1 data URI 더미, 실제 주소는
            data-original (lazy-load)
          div.item_info_cont
            .item_tit_box strong.item_name → 상품명
            .item_money_box strong.item_price span → "5,500원"
            .item_icon_box img[alt] → "구매수량별 차등할인"/"이벤트상품" 등
      - 상세 링크가 "../goods/..." 상대경로라 검색 URL 기준 urljoin 필요.
      - 품절 상품(실캡쳐 확인): <li class="item_soldout">, 사진 위
        strong.item_soldout_bg("SOLD OUT"), .item_icon_box img[alt="품절"]
    """

    BASE       = "https://www.dspmall.kr"
    LOGIN_PAGE = "https://www.dspmall.kr/intro/member.php?returnUrl=%2F"
    LOGIN_URL  = "https://www.dspmall.kr/member/login_ps.php"
    SEARCH_URL = "https://www.dspmall.kr/goods/goods_search.php"

    async def login(self):
        username = self.credentials.get("username", "")
        if not username:
            return
        password = get_site_password(self.config)
        if not password:
            raise LoginError(password_missing_message(self.config, self.site_name))

        await self._ensure_session()

        # 로그인 폼 페이지 먼저 방문(세션 쿠키 GD5SESSID 발급받기)
        async with self.session.get(self.LOGIN_PAGE, headers=self._headers) as resp:
            page_html = await resp.text()

        # v11.7: 사이트 gd_common.js의 $.ajaxSetup이 모든 AJAX에
        # X-CSRF-Token(<meta name="csrf-token">) 헤더를 붙인다 — 브라우저와 같게 보냄.
        m = re.search(r'<meta\s+name="csrf-token"\s+content="([^"]*)"', page_html or "")
        csrf_headers = {"X-CSRF-Token": m.group(1)} if m else {}

        login_data = {
            "returnUrl": "/",
            "loginId": username,
            "loginPwd": password,
            "mode": "login",
        }
        async with self.session.post(
            self.LOGIN_URL, data=login_data,
            headers={
                **self._headers,
                "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
                "X-Requested-With": "XMLHttpRequest",
                "Referer": self.LOGIN_PAGE,
                "Origin": self.BASE,
                "Accept": "application/json, text/javascript, */*; q=0.01",
                **csrf_headers,
            },
        ) as resp:
            body = await resp.text()

        # 응답이 JSON이면 code/message로 성공·실패 판정(실패 시 code/message 존재)
        try:
            data = json.loads(body)
        except (ValueError, json.JSONDecodeError):
            data = None

        if isinstance(data, dict) and (data.get("code") or data.get("message")):
            msg = data.get("message") or f"오류 코드 {data.get('code')}"
            # v11.7: 동성몰은 없는 아이디와 틀린 비밀번호에 모두 code 700
            # "회원정보를 찾을 수 없습니다"를 돌려줘 문구만으로는 구분이 안 됨.
            if str(data.get("code")) == "700":
                msg += " (아이디 또는 비밀번호 불일치 — 동성몰은 둘을 구분하지 않음)"
            raise LoginError(f"'{self.site_name}' 로그인 실패: {msg}")

        # 응답 본문에 로그인 실패 안내 문구가 그대로 담겨 오는 경우 방어
        if "일치하지 않" in (body or ""):
            alert_msg = self.extract_alert(body) or "아이디/비밀번호를 확인하세요."
            raise LoginError(f"'{self.site_name}' 로그인 실패: {alert_msg}")

        if not await self.verify_login():
            raise LoginError(f"'{self.site_name}' 로그인 실패. ID/비밀번호를 확인하세요.")
        self.logged_in = True

    async def verify_login(self) -> bool:
        await self._ensure_session()
        return len(self.session.cookie_jar.filter_cookies(YarlURL(self.BASE))) > 0

    async def search(self, query: str, max_results: int = 10) -> list:
        await self._ensure_session()

        search_url = f"{self.SEARCH_URL}?keyword={quote(query)}"
        async with self.session.get(search_url, headers={
            **self._headers, "Referer": self.BASE,
        }) as resp:
            html = await resp.text()

        # 비로그인 시: location.replace(".../intro/member.php...") 빈 셸 반환
        if "intro/member.php" in html and "goods_view.php" not in html:
            raise LoginError(f"'{self.site_name}' 로그인이 필요합니다. ID/비밀번호를 설정하세요.")

        soup = BeautifulSoup(html, "html.parser")
        products = []
        seen = set()

        # 상품 1개 = div.item_cont (실캡쳐 확인)
        for box in soup.select("div.item_cont"):
            try:
                link_el = box.select_one('a[href*="goods_view.php?goodsNo="]')
                name_el = box.select_one(".item_name")
                price_el = box.select_one(".item_price")
                if not (link_el and name_el and price_el):
                    continue
                href = link_el.get("href", "")
                m = re.search(r"goodsNo=(\d+)", href)
                if not m or m.group(1) in seen:
                    continue
                seen.add(m.group(1))

                name = self.clean_text(name_el.get_text())
                price = self.extract_price(price_el.get_text())
                if not name or price <= 0:
                    continue

                # 이미지는 lazy-load: src는 data URI 더미, 실제 주소는 data-original
                img_el = box.select_one(".item_photo_box img") or box.select_one("img")
                img_url = self.abs_img_url(self.pick_img_src(img_el), search_url)
                self.note_img_sample(str(box), missing=not img_url)

                # 품절(실캡쳐 확인): 바깥 li.item_soldout, 사진 위
                # strong.item_soldout_bg("SOLD OUT"), 아이콘 img[alt="품절"]
                li = box.find_parent("li")
                soldout = (
                    (li is not None and "item_soldout" in (li.get("class") or []))
                    or box.select_one(".item_soldout_bg") is not None
                    or box.select_one('.item_icon_box img[alt="품절"]') is not None
                )
                in_stock = not soldout

                products.append(Product(
                    name=name, price=price, unit_price=None,
                    url=urljoin(search_url, href), site_name=self.site_name,
                    image_url=img_url, in_stock=in_stock,
                ))
            except Exception:
                continue

        # 0건인데 "검색 결과 없음" 안내도 없으면 구조 변경으로 보고 응답 저장.
        # 실제 결과 없음 페이지(v7.4, 사용자 진단 파일): div.goods_no_data
        # "상품이 존재하지 않습니다." + strong.search_text_result "검색결과 0 개"
        no_result = (
            soup.select_one(".goods_no_data") is not None
            or re.search(r"상품이\s*존재하지\s*않|검색\s*결과가?\s*없|결과가\s*없|상품이\s*없", html)
            or re.search(r"검색결과\s*(?:<!--.*?-->\s*)?0\s*개", html, re.S)
        )
        if not products and not no_result:
            path = self.save_debug("검색결과", html)
            raise RuntimeError(
                f"'{self.site_name}' 검색 결과에서 상품 목록을 찾지 못했습니다"
                f"(사이트 구조 변경 가능) — 진단 파일: {path}")

        products.sort(key=lambda p: p.price if p.price > 0 else 999999999)
        return products[:max_results]


class PharmPayMallCrawler(BaseCrawler):
    """
    팜페이몰 (pharmpaymall.com) 전용 크롤러. — v7.3에서 추가.

    ASP.NET + 자체 'JDINS' 프론트엔드 프레임워크 기반. 루트(/)는 frameset으로
    /isLogin.aspx(자동로그인 쿠키 확인) → 없으면 /login.aspx(로그인 폼)로
    이동한다.

    로그인 (실계정 DevTools 캡쳐로 확인됨):
      - POST /loginChk.json  (form-urlencoded: userid, userpwd — 평문)
      - 응답: {"returnMapper": {"rtnCode": "OK", "rtnMessage": "",
               "rtnURL": "/login_confirm.aspx?loginHash=...&userCode=MEM...
                          &url=/usr/umain/umain.aspx", ...}, "baseMapper": {...}}
        rtnCode != "OK"면 실패(rtnMessage를 alert, E0001/E0002 등).
      - JDINS.sendAjaxJson은 rtnURL이 있으면 window.location으로 이동하므로
        브라우저와 같게 rtnURL을 GET해 로그인 확인 페이지를 거친다.
      - (v7.4 확인) login_confirm.aspx는 JS로 쿠키를 심는다:
          jdins.setCookie("loginHash", "<hash>"); jdins.setCookie("userCode", "MEM...")
        → $.cookie(key, value, {path:'/', domain: location.hostname}), 값은
        encodeURIComponent. 이 두 쿠키가 없으면 메인(/usr/umain/umain.aspx)은
        302 → /isLogin.aspx, 검색 .json은 302 → /logOutDiscon.json (비로그인
        실측). v7.3은 JS를 실행하지 않아 쿠키가 빠진 채 검색해 0건이었음.

    검색 (실계정 DevTools 캡쳐로 확인됨, '마스크' 검색):
      - POST /usr/UPT/UPT001R1.json (form-urlencoded, 값은 JSON 문자열)
          pageInfo    = {"viewListCnt":14,"viewPageCnt":5}
          formData    = {"page":"1", ..., "directType":"p", "goodsnm":"<검색어>"}
          requestsort = (빈 값)
      - 성공 판정(v8.1): 상품 배열이 있으면 성공. rtnCode=="ERR"/E코드만 오류
        (사이트 Jdins.sendAjaxJson 기준 — 검색 응답의 성공 코드값은 미확인).
      - 응답 상품 객체 키: goodsnm(상품명), stand(규격, "1매"),
        syncodenm(제조사), minprice(가격, 문자열 "180"), stocksum(재고,
        문자열), img2(상대경로 이미지), pmgcode(상품코드)
      - 상품 배열을 감싸는 상위 키는 캡쳐에 없어서, 응답에서 goodsnm을 가진
        dict 배열을 재귀로 찾는다(JDINS 그리드 응답은 보통
        returnMapper.rtnObject[그리드ID]).
      - 페이지당 14개(브라우저와 동일) — 최저가를 넓게 보려고 max_results*3개
        또는 마지막 페이지(14개 미만)까지 page를 올려 가며 요청한다.
      - 상품별 상세 페이지 GET 주소는 미확인이라 상품 링크는 사이트 홈으로 대체.
    """

    BASE       = "https://www.pharmpaymall.com"
    LOGIN_URL  = "https://www.pharmpaymall.com/loginChk.json"
    SEARCH_URL = "https://www.pharmpaymall.com/usr/UPT/UPT001R1.json"
    MAIN_URL   = "https://www.pharmpaymall.com/usr/umain/umain.aspx"
    PAGE_SIZE  = 14
    MAX_PAGES  = 5

    _AJAX_HEADERS = {
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "X-Requested-With": "XMLHttpRequest",
        "Accept": "application/json, text/javascript, */*; q=0.01",
    }

    async def login(self):
        username = self.credentials.get("username", "")
        if not username:
            return
        password = get_site_password(self.config)
        if not password:
            raise LoginError(password_missing_message(self.config, self.site_name))

        await self._ensure_session()

        # 로그인 폼 페이지 방문(세션 쿠키 발급)
        async with self.session.get(f"{self.BASE}/login.aspx", headers=self._headers) as resp:
            await resp.text()

        login_data = {"userid": username, "userpwd": password}
        async with self.session.post(
            self.LOGIN_URL, data=login_data,
            headers={
                **self._headers, **self._AJAX_HEADERS,
                "Referer": f"{self.BASE}/login.aspx",
                "Origin": self.BASE,
            },
        ) as resp:
            body = await resp.text()

        try:
            data = json.loads(body)
        except (ValueError, json.JSONDecodeError):
            raise LoginError(f"'{self.site_name}' 로그인 실패: 서버 응답을 해석할 수 없습니다.")

        rm = data.get("returnMapper") if isinstance(data, dict) else None
        if not isinstance(rm, dict):
            raise LoginError(f"'{self.site_name}' 로그인 실패: 응답에 returnMapper가 없습니다.")
        rtn_code = rm.get("rtnCode")
        if rtn_code != "OK":
            msg = rm.get("rtnMessage") or f"오류 코드 {rtn_code}"
            raise LoginError(f"'{self.site_name}' 로그인 실패: {msg}")

        # 브라우저처럼 rtnURL(/login_confirm.aspx?loginHash=...)로 이동해 로그인 완료.
        # ⚠️ 이 페이지는 서버 쿠키가 아니라 JS(jdins.setCookie → $.cookie, path=/,
        # domain=hostname)로 loginHash·userCode 쿠키를 심은 뒤 메인으로 이동함.
        # JS를 실행하지 않는 aiohttp에선 두 쿠키가 빠져, 이후 .json 요청이 전부
        # 302 → logOutDiscon.json으로 튕겨 검색이 안 됐음 → 같은 쿠키를 직접 설정.
        rtn_url = rm.get("rtnURL")
        if not rtn_url:
            raise LoginError(f"'{self.site_name}' 로그인 실패: 응답에 rtnURL이 없습니다.")
        confirm_url = urljoin(self.BASE + "/", rtn_url)
        async with self.session.get(
            confirm_url,
            headers={**self._headers, "Referer": f"{self.BASE}/login.aspx"},
        ) as resp:
            confirm_html = await resp.text(errors="replace")

        js_cookies = dict(re.findall(r'jdins\.setCookie\(\s*"(\w+)"\s*,\s*"([^"]*)"', confirm_html))
        query = parse_qs(urlparse(confirm_url).query)
        for key in ("loginHash", "userCode"):
            value = js_cookies.get(key) or (query.get(key) or [""])[0]
            if not value:
                raise LoginError(f"'{self.site_name}' 로그인 실패: {key} 값을 찾지 못했습니다.")
            self.session.cookie_jar.update_cookies(
                {key: quote(value, safe="!*'()-_.~")}, response_url=YarlURL(self.BASE + "/"))

        # 브라우저가 다음으로 여는 메인 페이지 — 비로그인이면 302 → isLogin.aspx
        async with self.session.get(
            self.MAIN_URL, headers={**self._headers, "Referer": confirm_url}, allow_redirects=False,
        ) as resp:
            main_status = resp.status
            main_loc = resp.headers.get("Location", "")
            await resp.read()
        if main_status in (301, 302, 303, 307, 308) and ("isLogin" in main_loc or "login" in main_loc.lower()):
            raise LoginError(f"'{self.site_name}' 로그인 응답은 성공이지만 메인 페이지 접근이 거부됩니다 ({main_loc})")
        self.logged_in = True

    async def verify_login(self) -> bool:
        return self.logged_in

    @classmethod
    def _find_items(cls, obj):
        """응답 JSON에서 goodsnm 키를 가진 dict 배열을 재귀로 찾는다."""
        if isinstance(obj, list):
            if obj and all(isinstance(x, dict) for x in obj) and "goodsnm" in obj[0]:
                return obj
            for x in obj:
                found = cls._find_items(x)
                if found is not None:
                    return found
        elif isinstance(obj, dict):
            for v in obj.values():
                found = cls._find_items(v)
                if found is not None:
                    return found
        return None

    async def _fetch_page(self, query: str, page: int):
        form = {
            "page": str(page), "sortkey": "", "gc2code": "", "gc3code": "",
            "drugcode": "", "drugfg": "", "url": "", "abcd": "", "gc1code": "",
            "directType": "p", "smvcode": "", "searchType": "", "syncodenm": "",
            "goodsnm": query,
        }
        payload = {
            "pageInfo": json.dumps({"viewListCnt": self.PAGE_SIZE, "viewPageCnt": 5},
                                   separators=(",", ":")),
            "formData": json.dumps(form, ensure_ascii=False, separators=(",", ":")),
            "requestsort": "",
        }
        async with self.session.post(
            self.SEARCH_URL, data=payload,
            headers={
                **self._headers, **self._AJAX_HEADERS,
                "Referer": self.MAIN_URL,
                "Origin": self.BASE,
            },
            allow_redirects=False,
        ) as resp:
            status = resp.status
            location = resp.headers.get("Location", "")
            body = await resp.text()

        # 세션이 없거나 끊기면 302 → /logOutDiscon.json (확인됨)
        if status in (301, 302, 303, 307, 308):
            if "logOut" in location or "login" in location.lower():
                raise LoginError(f"'{self.site_name}' 로그인 세션이 끊겼습니다 ({location}) — 다시 검색하거나 로그인 정보를 확인하세요")
            raise RuntimeError(f"'{self.site_name}' 검색 요청이 다른 주소로 이동했습니다 (HTTP {status}, {location})")

        try:
            data = json.loads(body.lstrip("\ufeff"))
        except (ValueError, json.JSONDecodeError):
            # 세션 만료 시 JSON 대신 로그인 페이지 HTML이 오는 경우
            if "<form" in body.lower() and "login" in body.lower():
                raise LoginError(f"'{self.site_name}' 로그인이 필요합니다. ID/비밀번호를 설정하세요.")
            path = self.save_debug("검색응답", body)
            raise RuntimeError(f"'{self.site_name}' 검색 응답을 해석할 수 없습니다 (HTTP {status}) — 진단 파일: {path}")

        rm = data.get("returnMapper") if isinstance(data, dict) else None
        rm = rm if isinstance(rm, dict) else {}
        code = str(rm.get("rtnCode") or "")
        # 세션 종료: logOutDiscon.json과 같은 E9999 + rtnURL=/isLogin.aspx (비로그인 실측)
        if code == "E9999" or "isLogin" in str(rm.get("rtnURL") or ""):
            raise LoginError(f"'{self.site_name}' 로그인 세션이 끊겼습니다 — 다시 검색하거나 로그인 정보를 확인하세요")

        # 상품 배열이 있으면 rtnCode와 무관하게 성공. 사이트 JS(Jdins.sendAjaxJson)는
        # rtnCode=="ERR"만 오류로 보고, 성공 코드는 API마다 "OK"/"0000" 등으로 다름.
        # v7.3~v8.0은 "OK"가 아니면 전부 오류로 처리해 결과가 있어도 '오류'로 떴음.
        items = self._find_items(data)
        if items is not None:
            return items
        if code == "ERR" or re.fullmatch(r"E\d+", code):
            path = self.save_debug("검색응답", body, ext="json")
            msg = rm.get("rtnMessage") or code
            raise RuntimeError(f"'{self.site_name}' 검색 오류: {msg} (rtnCode={code}) — 진단 파일: {path}")
        # 결과 0건일 때도 배열 자체가 없을 수 있음 — 구조 확인용으로 저장만
        self.save_debug("검색응답", body, ext="json")
        return []

    @classmethod
    def _to_int(cls, v) -> int:
        """minprice/stocksum 값(문자열·숫자, "1,200"·"180.00" 형태 포함) → 정수"""
        t = str(v if v is not None else "").replace(",", "").strip()
        try:
            return int(float(t))
        except ValueError:
            return cls.extract_price(t)

    async def search(self, query: str, max_results: int = 10) -> list:
        await self._ensure_session()

        items = []
        for page in range(1, self.MAX_PAGES + 1):
            try:
                page_items = await self._fetch_page(query, page)
            except Exception:
                # 2페이지 이후 실패는 이미 받은 결과를 살림 (1페이지 실패만 오류로 표시)
                if items:
                    break
                raise
            items.extend(page_items)
            if len(page_items) < self.PAGE_SIZE or len(items) >= max_results * 3:
                break

        products = []
        seen = set()
        for item in items:
            try:
                code = item.get("pmgcode") or ""
                if code and code in seen:
                    continue
                seen.add(code)

                name = self.clean_text(item.get("goodsnm") or "")
                price = self._to_int(item.get("minprice"))
                if not name or price <= 0:
                    continue
                stand = self.clean_text(item.get("stand") or "")
                maker = self.clean_text(item.get("syncodenm") or "")
                stock_raw = item.get("stocksum")
                in_stock = self.stock_in(stock_raw)
                img = item.get("img2") or ""
                # v10.0: 이미지 없는 상품은 img2가 "/imageFiles/product"처럼 파일명 없는
                # 폴더 경로로 옴(사용자 진단 파일) — 요청하면 응답 없이 10초 시간 초과
                if img and "." not in img.rstrip("/").rsplit("/", 1)[-1]:
                    img = ""
                self.note_img_sample(item, missing=not img)

                products.append(Product(
                    name=f"{name} ({stand})" if stand else name,
                    price=price,
                    unit_price=stand or None,
                    url=f"{self.BASE}/",
                    site_name=self.site_name,
                    image_url=urljoin(self.BASE + "/", img) if img else None,
                    in_stock=in_stock,
                    extra_info={"제조사": maker} if maker else {},
                ))
            except Exception:
                continue

        products.sort(key=lambda p: p.price if p.price > 0 else 999999999)
        return products[:max_results]


class SunmePharmCrawler(BaseCrawler):
    """
    선미약품 (sunmepharm.com) 전용 크롤러. — v11.2에서 추가.

    Classic ASP 기반 약품 도매 '웹주문시스템(WOS)' 공용 플랫폼(엠디약품·
    bizmedikorea·kodc 등과 같은 솔루션 — Order.js의 hardcoding 분기로 확인).
    https 미지원(인증서가 다른 도메인) → http로만 접속.

    로그인 (공개 로그인 페이지 HTML/JS + 실요청으로 확인):
      - 폼: /Contents/Main/MainD.asp 의 form#frmLogin, JS SubmitForm()이
        action을 "http://sunmepharm.com/Common/Certify/Login.asp"로 바꿔 POST.
      - 필드: tx_id, tx_pw (chkSaveId/chkSavePwd는 체크박스 — 미체크 시 전송 안 됨)
      - 비밀번호: 페이지의 input#pwdencyn 값이 'Y'면 Base64(UTF-8) 인코딩,
        아니면 평문. 선미약품은 값이 ""(평문) — 크롤러는 페이지 값을 읽어 따름.
      - 실패 응답(실측, 없는 계정): 200 + 
          alert('아이디 또는 비밀번호가 잘못됐습니다.\\n\\n다시 확인해주세요.');
          location.href='../../Intro.asp';
      - 성공 응답 형식은 미확인 → 주문 페이지 접근 가능 여부로 판정.

    주문(검색) 페이지: /Service/Order/Order.asp
      - 비로그인 시(실측) 82바이트
        <script>location.replace('http://sunmepharm.com');</script>만 반환.
      - 검색 폼 form#frmSearch (Order.js 확인): 제품명 input#tx_physic,
        제조사 input#tx_maker, 정렬 select#so/#so2, 구분 #df. 폼 method는
        미확인이라 Classic ASP의 Request()가 둘 다 읽도록 쿼리스트링과 POST
        본문에 같은 값을 넣어 보냄.
      - 결과 표(Order.js·style.css 확인): form#frmOrder table.tbl_list,
        상품 1행 = tr.ln_physic, 제품명 칸 td.td_nm > a.physic_nm
        (href에 pc=제품코드 / wPhyCd=), 수량 input[name^=qty_].
        Order.js의 colPhysicPos=2 → 제품명이 보통 3번째 칸(td:eq(2)).
      - 표 머리글은 글자 대신 th.titleN 배경 이미지(color1_thNNN.gif)라
        이미지를 직접 확인해 번호→열 이름을 매핑(TITLE_MAP). 예: title3=제품명,
        title6=단가, title52=재고, title59=보험가.
      - ⚠️ 로그인 후 결과 HTML은 실계정 캡처 전이라 위 구조로 추정 파싱.
        상품을 못 찾으면 응답을 debug 폴더에 저장하고 오류로 알림.
    """

    BASE       = "http://sunmepharm.com"
    LOGIN_PAGE = "http://sunmepharm.com/Contents/Main/MainD.asp"
    LOGIN_URL  = "http://sunmepharm.com/Common/Certify/Login.asp"
    ORDER_URL  = "http://sunmepharm.com/Service/Order/Order.asp"

    # th.titleN → 열 이름 (Images/Content/color1_thNNN.gif 실측)
    TITLE_MAP = {
        1: "KD코드", 2: "제조사", 3: "제품명", 4: "규격", 5: "구분", 6: "단가",
        7: "수량", 8: "선택", 10: "순번", 14: "공급가", 30: "금액", 52: "재고",
        59: "보험가", 60: "할인율",
    }
    PRICE_COLS = ("단가", "공급가", "판매가", "약국가", "금액")

    @staticmethod
    def _decode(raw: bytes) -> str:
        # 헤더는 utf-8, 일부 페이지 meta는 euc-kr — 실제 바이트로 판별
        try:
            return raw.decode("utf-8")
        except UnicodeDecodeError:
            return raw.decode("cp949", errors="replace")

    def _not_logged_in(self, html: str) -> bool:
        return (len(html) < 400 and "location.replace" in html
                and "Order.asp" not in html and "tbl_list" not in html)

    async def login(self):
        username = self.credentials.get("username", "")
        if not username:
            return
        password = get_site_password(self.config)
        if not password:
            raise LoginError(password_missing_message(self.config, self.site_name))
        await self._ensure_session()

        async with self.session.get(self.LOGIN_PAGE, headers=self._headers) as resp:
            page = self._decode(await resp.read())
        m = re.search(r'id="pwdencyn"\s+value="([^"]*)"', page)
        if m and m.group(1).upper() == "Y":
            password = base64.b64encode(password.encode("utf-8")).decode("ascii")

        async with self.session.post(
            self.LOGIN_URL, data={"tx_id": username, "tx_pw": password},
            headers={**self._headers, "Referer": self.LOGIN_PAGE, "Origin": self.BASE},
        ) as resp:
            body = self._decode(await resp.read())

        alert = self.extract_alert(body)
        if alert and re.search(r"잘못|일치|확인|없는|실패|승인|중지|정지", alert):
            raise LoginError(f"'{self.site_name}' 로그인 실패: {alert}")

        # 성공 응답의 이동 주소가 있으면 브라우저처럼 따라가 세션을 마무리
        nxt = self.extract_js_redirect(body)
        if nxt and "Intro.asp" not in nxt:
            try:
                async with self.session.get(urljoin(self.LOGIN_URL, nxt),
                                            headers=self._headers) as resp:
                    await resp.read()
            except Exception:
                pass

        if not await self.verify_login():
            path = self.save_debug("로그인응답", body)
            raise LoginError(f"'{self.site_name}' 로그인 실패: {alert or 'ID/비밀번호를 확인하세요.'}"
                             f" — 진단 파일: {path}")
        self.logged_in = True

    async def verify_login(self) -> bool:
        await self._ensure_session()
        try:
            async with self.session.get(self.ORDER_URL, headers=self._headers) as resp:
                html = self._decode(await resp.read())
        except Exception:
            return False
        return not self._not_logged_in(html)

    async def _fetch_search(self, query: str, enc: str):
        q = quote(query, encoding=enc)
        url = f"{self.ORDER_URL}?tx_physic={q}&tx_maker="
        body = f"tx_physic={q}&tx_maker="
        async with self.session.post(url, data=body, headers={
            **self._headers, "Referer": self.ORDER_URL,
            "Content-Type": "application/x-www-form-urlencoded",
        }) as resp:
            return url, self._decode(await resp.read())

    def _column_map(self, table) -> dict:
        """머리글 th(titleN 클래스 또는 글자) → {열 이름: td 인덱스}"""
        cols = {}
        head = None
        for tr in table.select("tr"):
            if tr.find("th") and not tr.find("td"):
                head = tr
                break
        if head is None:
            return cols
        idx = 0
        for th in head.find_all("th"):
            label = ""
            for c in th.get("class") or []:
                m = re.fullmatch(r"title(\d+)", c)
                if m:
                    label = self.TITLE_MAP.get(int(m.group(1)), "")
            label = label or self.clean_text(th.get_text())
            if label and label not in cols:
                cols[label] = idx
            try:
                idx += int(th.get("colspan") or 1)
            except ValueError:
                idx += 1
        return cols

    @staticmethod
    def _int_or_none(text):
        t = re.sub(r"[^\d-]", "", text or "")
        try:
            return int(t) if t not in ("", "-") else None
        except ValueError:
            return None

    def _parse(self, html: str, page_url: str) -> list:
        soup = BeautifulSoup(html, "html.parser")
        rows = soup.select("tr.ln_physic")
        if not rows:
            return []
        table = rows[0].find_parent("table")
        cols = self._column_map(table) if table else {}
        products, seen = [], set()
        for tr in rows:
            try:
                tds = tr.find_all("td", recursive=False)
                name_a = tr.select_one("a.physic_nm") or tr.select_one("td.td_nm a")
                if name_a is not None:
                    name = self.clean_text(name_a.get_text())
                elif "제품명" in cols and cols["제품명"] < len(tds):
                    name = self.clean_text(tds[cols["제품명"]].get_text())
                else:
                    continue
                if not name:
                    continue

                def cell(label):
                    i = cols.get(label)
                    return self.clean_text(tds[i].get_text()) if i is not None and i < len(tds) else ""

                price = 0
                for label in self.PRICE_COLS:
                    price = self.extract_price(cell(label))
                    if price > 0:
                        break
                if price <= 0:
                    continue

                href = name_a.get("href", "") if name_a is not None else ""
                m = re.search(r"[?&]pc=([^&]+)", href)
                key = m.group(1) if m else f"{name}|{price}"
                if key in seen:
                    continue
                seen.add(key)

                stock_txt = cell("재고")
                if re.search(r"불가|^\s*[X×]\s*$", stock_txt or ""):
                    in_stock = False
                else:
                    in_stock = self.stock_in(stock_txt) and not self.soldout_mark(tr)

                extra = {}
                for label in ("제조사", "규격", "보험가", "KD코드"):
                    v = cell(label)
                    if v:
                        extra[label] = v
                if stock_txt:
                    extra["재고"] = stock_txt
                spec = extra.get("규격")
                self.note_img_sample(str(tr), missing=True)
                products.append(Product(
                    name=name, price=price, unit_price=spec,
                    url=page_url, site_name=self.site_name,
                    image_url=None, in_stock=in_stock, extra_info=extra,
                ))
            except Exception:
                continue
        return products

    async def search(self, query: str, max_results: int = 10) -> list:
        await self._ensure_session()
        url, html = await self._fetch_search(query, "utf-8")
        if self._not_logged_in(html):
            raise LoginError(f"'{self.site_name}' 로그인이 필요합니다. ID/비밀번호를 설정하세요.")

        # 검색어 칸에 되돌아온 값이 깨졌으면 EUC-KR로 다시 요청
        el = BeautifulSoup(html, "html.parser").select_one("#tx_physic")
        echoed = el.get("value") if el is not None else None
        if echoed is not None and echoed.strip() != query.strip() and not query.isascii():
            url2, html2 = await self._fetch_search(query, "cp949")
            if not self._not_logged_in(html2):
                url, html = url2, html2

        products = self._parse(html, url)
        if not products:
            no_result = re.search(
                r"검색\s*결과가?\s*없|조회된\s*(?:제품|자료|데이터|내역)?\s*(?:이|가)?\s*없|"
                r"제품이\s*없|자료가\s*없|데이터가\s*없|내역이\s*없", html)
            if not no_result:
                path = self.save_debug("검색결과", html)
                raise RuntimeError(
                    f"'{self.site_name}' 검색 결과에서 상품 목록을 찾지 못했습니다"
                    f"(결과 구조 미확인) — 진단 파일: {path}")

        products.sort(key=lambda p: p.price if p.price > 0 else 999999999)
        return products[:max_results]


class DongwhaEmallCrawler(BaseCrawler):
    """
    동화eMall (www.dw1897.co.kr/emall) 전용 크롤러. — v11.5에서 추가.

    동화약품 자체 도매몰. 자체 'Beo' 프레임워크(jQuery) + logimax 프록시 API 구조.
    모든 요청은 POST application/x-www-form-urlencoded, 응답은 JSON
    {"success", "resultCode", "message", "data": [...], "total"}. (2026-11-27 실계정 확인)

    로그인: POST /emall/proxy/logimax/auth/login
        coakey=USER_CO_LOGIN_R_001, IN_USER_ID, IN_PASSWD(평문), IN_DEVICE=D
        - 성공: data[0].OUT_CODE == "2" (세션은 서버 JSESSIONID 쿠키로 유지.
          브라우저는 data[0]을 sessionStorage에 저장할 뿐 이후 요청에 쓰지 않음)
        - 98/99: 비밀번호 변경 대상(OUT_MSG 안내). 그 외: OUT_MSG가 실패 사유
        - 없는 아이디: success=false, data=[], message에 "ORA-20000: 해당 아이디는
          정보가 없습니다." (가짜 계정으로 실측)
    검색: POST /emall/proxy/logimax/coa/extstore
        coakey=USER_PRODUCT_R_001, IN_JOB=ALL, IN_SEARCH_NM=검색어 (search.js 확인)
        - 비로그인/세션 만료: data 없이 resultCode=8, "[세션종료]로그인 후 사용하세요" (실측)
        - 상품 필드: ITEM_NM(표시명), ERP_ITEM_NM(ERP명), SALE_PRICE(판매가, 문자열),
          SALE_UNIT_PRICE(낱개 단가), ORDER_UNIT·BOX_QTY(화면 "BOX/20"), MIN_QTY,
          IMG_FILE1(→ /emall/uploadimage/{IMG_FILE1}.png), ITEM_CD
        - 품절: SOLD_OUT_YN == "Y" → 화면 "품절" 오버레이(div.pr-soldout).
          ASSIGN_YN == "Y" → "담당자에게 문의 부탁드립니다" 오버레이(div.pr-assign),
          장바구니 버튼 숨김·가격 0원 → 온라인 주문 불가라 품절로 처리 (실측)
        - 상품 상세는 href="#" 팝업(POST)이라 브라우저로 바로 열 주소가 없음 → 메인 주소
    """

    BASE       = "https://www.dw1897.co.kr"
    LOGIN_API  = "https://www.dw1897.co.kr/emall/proxy/logimax/auth/login"
    STORE_API  = "https://www.dw1897.co.kr/emall/proxy/logimax/coa/extstore"
    LOGIN_PAGE = "https://www.dw1897.co.kr/emall/"
    MAIN_PAGE  = "https://www.dw1897.co.kr/emall/home/main"
    IMG_BASE   = "https://www.dw1897.co.kr/emall/uploadimage/"

    def _api_headers(self):
        return {
            **self._headers,
            "Content-Type": "application/x-www-form-urlencoded; charset=utf-8",
            "Accept": "application/json, text/javascript, */*; q=0.01",
            "X-Requested-With": "XMLHttpRequest",
            "Origin": self.BASE,
            "Referer": self.LOGIN_PAGE,
            "connection_type": "web_emall",  # 사이트 JS(Beo.net.ajax)가 붙이는 헤더
        }

    async def _post_json(self, url, data):
        await self._ensure_session()
        async with self.session.post(url, data=data, headers=self._api_headers()) as resp:
            text = await resp.text()
        try:
            return json.loads(text)
        except Exception:
            path = self.save_debug("응답", text)
            raise RuntimeError(f"'{self.site_name}' 응답 형식이 예상과 다릅니다(JSON 아님) — 진단 파일: {path}")

    async def login(self):
        username = self.credentials.get("username", "")
        if not username:
            return
        password = get_site_password(self.config)
        if not password:
            raise LoginError(password_missing_message(self.config, self.site_name))

        await self._ensure_session()
        try:  # JSESSIONID 먼저 받기 (브라우저와 같은 순서)
            async with self.session.get(self.LOGIN_PAGE) as r:
                await r.read()
        except Exception:
            pass

        j = await self._post_json(self.LOGIN_API, {
            "coakey": "USER_CO_LOGIN_R_001",
            "IN_USER_ID": username,
            "IN_PASSWD": password,
            "IN_DEVICE": "D",
        })
        rows = j.get("data") or []
        row = rows[0] if rows and isinstance(rows[0], dict) else {}
        code = str(row.get("OUT_CODE", "")).strip()
        if code == "2":
            self.logged_in = True
            return
        msg = self.clean_text(str(row.get("OUT_MSG") or ""))
        if not msg:
            m = re.search(r"ORA-\d+:\s*([^\n\\]+)", str(j.get("message") or ""))
            msg = self.clean_text(m.group(1)) if m else ""
        if code in ("98", "99"):
            raise LoginError(f"'{self.site_name}' 비밀번호 변경 필요 — 사이트에서 변경 후 다시 시도하세요"
                             + (f" ({msg})" if msg else ""))
        raise LoginError(f"'{self.site_name}' 로그인 실패" + (f": {msg}" if msg else ". ID/비밀번호를 확인하세요."))

    async def verify_login(self) -> bool:
        return self.logged_in

    async def search(self, query: str, max_results: int = 10) -> list:
        j = await self._post_json(self.STORE_API, {
            "coakey": "USER_PRODUCT_R_001",
            "IN_JOB": "ALL",
            "IN_SEARCH_NM": query,
        })
        if "data" not in j:
            msg = self.clean_text(str(j.get("message") or ""))
            if j.get("resultCode") == 8 or "로그인" in msg:
                raise LoginError(f"'{self.site_name}' 로그인 세션이 없습니다 — 로그인 설정을 확인하세요")
            raise RuntimeError(f"'{self.site_name}' 검색 실패" + (f": {msg[:100]}" if msg else ""))

        products = []
        for d in j.get("data") or []:
            if not isinstance(d, dict):
                continue
            try:
                name = self.clean_text(str(d.get("ITEM_NM") or d.get("ERP_ITEM_NM") or ""))
                if not name:
                    continue
                price = self.extract_price(str(d.get("SALE_PRICE") or ""))
                unit = str(d.get("ORDER_UNIT") or "").strip()
                box = str(d.get("BOX_QTY") or "").strip()
                spec = f"{unit}/{box}" if unit and box else (unit or None)
                sold_out = str(d.get("SOLD_OUT_YN") or "").upper() == "Y"
                assign = str(d.get("ASSIGN_YN") or "").upper() == "Y"
                img = str(d.get("IMG_FILE1") or "").strip()
                img_url = f"{self.IMG_BASE}{img}.png" if img else None
                extra = {"제조사": "동화약품"}
                erp_nm = self.clean_text(str(d.get("ERP_ITEM_NM") or ""))
                if erp_nm and erp_nm != name:
                    extra["ERP명"] = erp_nm
                unit_price = self.extract_price(str(d.get("SALE_UNIT_PRICE") or ""))
                if unit_price > 0:
                    extra["낱개단가"] = f"{unit_price:,}원"
                if assign:
                    extra["비고"] = "담당자 문의 상품"
                min_qty = self.extract_price(str(d.get("MIN_QTY") or ""))
                self.note_img_sample(d, missing=not img_url)
                products.append(Product(
                    name=name, price=price, unit_price=spec,
                    url=self.MAIN_PAGE, site_name=self.site_name, image_url=img_url,
                    min_order_qty=min_qty or None,
                    in_stock=price > 0 and not sold_out and not assign,
                    extra_info=extra,
                ))
            except Exception:
                continue

        products.sort(key=lambda p: p.price if p.price > 0 else 999999999)
        return products[:max_results]


class PremionCrawler(BaseCrawler):
    """
    GC 프리미온 (premion.gccorp.com) 전용 크롤러. — v11.6에서 추가.

    GC녹십자 자체 약국 몰. Vue SPA + /api JSON. 모든 /api 요청·응답 본문이 AES로
    암호화돼 오감 (2026-11-27 실계정 확인):
      - 전송 암호화: AES-256-CBC/PKCS7, 키 = 32자 hex 문자열(ASCII 그대로 키).
        본문 = base64( IV의 hex 32자(ASCII) + 암호문 ), Content-Type: application/json.
        응답도 같은 형식. 토큰 없음·만료 시엔 평문 JSON 401 {"error":"Unauthorized"}.
      - 로그인 필드 암호화: PBKDF2-HMAC-SHA1(passphrase, salt 16B, 10000회 → 16B 키) +
        AES-128-CBC/PKCS7. {"iv": hex, "salt": hex, "str": base64}.
    로그인: POST /api/base/auth/login  평문 {userID: {iv,salt,str}, password: SHA256 hex}
        - userID는 위 {iv,salt,str} 객체, password는 SHA-256(UTF-8) 소문자 hex 64자 문자열
          (사이트 로그인 폼 JS 확인. 객체를 보내면 서버 500 "LinkedHashMap cannot be cast to String")
        - 성공: 응답에 token(JWT, 10분), refreshToken. 이후 요청 헤더
          Authorization: "Bearer+" + token (사이트 JS와 동일)
        - 실패: HTTP 200, token 없이 message에 "입력한 정보와 일치하는 사용자가 존재하지
          않습니다.<br/>..." (가짜 계정으로 실측)
    검색: POST /api/product/getProductTotalList {GroupCode:"56", SearchName, SearchSort:"name"}
        - "56" = 최상위 'Brand' 분류(헤더 검색창과 동일). 결과 배열에 가격은 없음.
        - 품절: IsSoldOutProduct / SoldOutProduct == true (화면 "SOLD OUT"), SellProduct=false면 판매 안 함
        - ProductName(표시명), ThumbnailUrl(상대 경로), MinQuantity, OrderUnitQuantity,
          OrderableStockQuantity(주문 가능 재고)
    가격: POST /api/product/productOrgQtySale {ProductCode} → 수량별 단가 배열
        - rownum 1의 Price = 기본 단가, 이후 행 = Qty 이상 주문 시 할인 단가(Price 0 행은 끝 표시)
        - ProductName = ERP 품목명(규격·제조사 포함, 예 "비맥스골드정 60TAB-2EA 한풍제약")
    GC 제품만 판매 — 타사 제품 검색은 0건이 정상.
    """

    BASE        = "https://premion.gccorp.com"
    LOGIN_API   = "https://premion.gccorp.com/api/base/auth/login"
    SEARCH_API  = "https://premion.gccorp.com/api/product/getProductTotalList"
    PRICE_API   = "https://premion.gccorp.com/api/product/productOrgQtySale"
    PRODUCT_URL = "https://premion.gccorp.com/market-on/product/{code}"
    BRAND_ROOT  = "56"

    # 사이트 JS(app.*.js)에 들어 있는 고정값 — 사이트가 바뀌면 같이 갱신해야 함
    TRANSPORT_KEY    = "4d526b222be7d09c526cd363e3ebe215"   # 32자 hex 문자열 (JS: Base64.parse(Hex 리터럴→문자열))
    LOGIN_PASSPHRASE = "vmflaldhs21!"   # 12자 (app.js 리터럴)
    PBKDF2_ITER      = 10000

    def __init__(self, site_config: dict):
        super().__init__(site_config)
        self._token = None

    # ── 암호화 ──
    @staticmethod
    def _aes_cbc(key: bytes, iv: bytes, data: bytes, encrypt: bool) -> bytes:
        from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
        from cryptography.hazmat.primitives import padding
        c = Cipher(algorithms.AES(key), modes.CBC(iv))
        if encrypt:
            p = padding.PKCS7(128).padder()
            data = p.update(data) + p.finalize()
            e = c.encryptor()
            return e.update(data) + e.finalize()
        d = c.decryptor()
        out = d.update(data) + d.finalize()
        u = padding.PKCS7(128).unpadder()
        return u.update(out) + u.finalize()

    def _check_crypto(self):
        try:
            import cryptography  # noqa: F401
        except ImportError:
            raise LoginError(f"'{self.site_name}'은 cryptography 패키지가 필요합니다 — pip install cryptography")

    def _encrypt_body(self, obj) -> str:
        import os
        iv = os.urandom(16)
        ct = self._aes_cbc(self.TRANSPORT_KEY.encode(), iv,
                           json.dumps(obj, ensure_ascii=False).encode("utf-8"), True)
        return base64.b64encode(iv.hex().encode() + ct).decode()

    def _decrypt_body(self, text: str):
        raw = base64.b64decode(text.strip())
        iv = bytes.fromhex(raw[:32].decode("ascii"))
        return json.loads(self._aes_cbc(self.TRANSPORT_KEY.encode(), iv, raw[32:], False).decode("utf-8"))

    def _encrypt_field(self, value: str) -> dict:
        import os, hashlib
        salt, iv = os.urandom(16), os.urandom(16)
        key = hashlib.pbkdf2_hmac("sha1", self.LOGIN_PASSPHRASE.encode("utf-8"), salt, self.PBKDF2_ITER, 16)
        ct = self._aes_cbc(key, iv, value.encode("utf-8"), True)
        return {"iv": iv.hex(), "salt": salt.hex(), "str": base64.b64encode(ct).decode()}

    async def _api(self, url, obj, auth=True):
        """암호화해 POST하고 복호화한 JSON을 돌려줌. (status, data) — 평문 오류 응답이면 data는 dict"""
        await self._ensure_session()
        headers = {
            **self._headers,
            "Content-Type": "application/json",
            "Accept": "application/json, text/plain, */*",
            "Origin": self.BASE,
            "Referer": self.BASE + "/",
        }
        if auth and self._token:
            headers["Authorization"] = "Bearer+" + self._token
        async with self.session.post(url, data=self._encrypt_body(obj), headers=headers) as resp:
            status, text = resp.status, await resp.text()
        t = (text or "").strip()
        if not t:
            return status, None
        if t.startswith("{") or t.startswith("["):   # 평문 오류(401/500 등)
            try:
                return status, json.loads(t)
            except Exception:
                pass
        try:
            return status, self._decrypt_body(t)
        except Exception:
            path = self.save_debug(f"응답{status}", text)
            raise RuntimeError(f"'{self.site_name}' 응답을 해석할 수 없습니다(암호화 방식 변경 가능성) — 진단 파일: {path}")

    async def login(self):
        username = self.credentials.get("username", "")
        if not username:
            return
        password = get_site_password(self.config)
        if not password:
            raise LoginError(password_missing_message(self.config, self.site_name))
        self._check_crypto()
        import hashlib

        status, j = await self._api(self.LOGIN_API, {
            "userID": self._encrypt_field(username),
            "password": hashlib.sha256(password.encode("utf-8")).hexdigest(),  # 사이트 JS: SHA256(pass)
        }, auth=False)
        if isinstance(j, dict) and j.get("token"):
            self._token = str(j["token"])
            self.logged_in = True
            return
        msg = ""
        if isinstance(j, dict):
            msg = str(j.get("loginMessage") or j.get("message") or "")
            msg = self.clean_text(re.sub(r"<br\s*/?>", " ", msg))
        if status in (401, 403) and not msg:
            msg = "아이디 또는 비밀번호가 올바르지 않습니다"
        raise LoginError(f"'{self.site_name}' 로그인 실패" + (f": {msg[:120]}" if msg else ". ID/비밀번호를 확인하세요."))

    async def verify_login(self) -> bool:
        return self.logged_in

    async def _price_rows(self, code):
        try:
            status, rows = await self._api(self.PRICE_API, {"ProductCode": code})
        except Exception:
            return []
        return rows if isinstance(rows, list) else []

    async def search(self, query: str, max_results: int = 10) -> list:
        self._check_crypto()
        status, data = await self._api(self.SEARCH_API, {
            "GroupCode": self.BRAND_ROOT, "SearchName": query, "SearchSort": "name",
        })
        if status == 401:
            raise LoginError(f"'{self.site_name}' 로그인 세션이 없습니다 — 로그인 설정을 확인하세요")
        if not isinstance(data, list):
            msg = self.clean_text(str((data or {}).get("message") or "")) if isinstance(data, dict) else ""
            raise RuntimeError(f"'{self.site_name}' 검색 실패 (HTTP {status})" + (f": {msg[:100]}" if msg else ""))

        items = [d for d in data if isinstance(d, dict) and d.get("ProductCode")
                 and d.get("UseProduct", True) is not False]
        items = items[:max(max_results * 2, max_results)]
        price_lists = await asyncio.gather(*(self._price_rows(d["ProductCode"]) for d in items))

        products = []
        for d, rows in zip(items, price_lists):
            try:
                name = self.clean_text(str(d.get("ProductName") or ""))
                if not name:
                    continue
                code = str(d.get("ProductCode"))
                rows = sorted((r for r in rows if isinstance(r, dict)),
                              key=lambda r: int(r.get("rownum") or 0))
                base = rows[0] if rows else {}
                price = self.extract_price(str(base.get("Price") or ""))
                sold_out = bool(d.get("IsSoldOutProduct") or d.get("SoldOutProduct"))
                not_sell = d.get("SellProduct") is False
                extra = {}
                erp = self.clean_text(str(base.get("ProductName") or ""))
                if erp and erp != name:
                    extra["품목명"] = erp
                tiers = []
                for r in rows[1:]:
                    p, q = self.extract_price(str(r.get("Price") or "")), self.extract_price(str(r.get("Qty") or ""))
                    if p > 0 and q > 1:
                        tiers.append(f"{q:,}개↑ {p:,}원")
                if tiers:
                    extra["수량할인"] = ", ".join(tiers)
                unit = d.get("OrderUnitQuantity")
                if unit and str(unit) not in ("0", "1"):
                    extra["주문단위"] = f"{unit}개"
                if not_sell:
                    extra["비고"] = "판매 중지"
                thumb = str(d.get("ThumbnailUrl") or "").strip()
                img_url = self.BASE + quote(thumb, safe="/:%") if thumb.startswith("/") else (thumb or None)
                min_qty = self.extract_price(str(d.get("MinQuantity") or ""))
                self.note_img_sample(d, missing=not img_url)
                products.append(Product(
                    name=name, price=price, unit_price=None,
                    url=self.PRODUCT_URL.format(code=code), site_name=self.site_name,
                    image_url=img_url, min_order_qty=min_qty or None,
                    in_stock=price > 0 and not sold_out and not not_sell,
                    extra_info=extra,
                ))
            except Exception:
                continue

        products.sort(key=lambda p: p.price if p.price > 0 else 999999999)
        return products[:max_results]


CUSTOM_CRAWLERS = {
    "baropharm":      BaroPharmCrawler,
    "upharmmall":     UPharmMallCrawler,
    "hmpmall":        HMPMallCrawler,
    "platpharm":      PlatPharmCrawler,
    "saeropharm":     SaeroPharmCrawler,
    "pharmnutrition": PharmNutritionCrawler,
    "desimone":       DesimoneCrawler,
    "pharmstreet":    PharmStreetCrawler,
    "smartpharm":     SmartPharmCrawler,
    "cupharm":        CupharmCrawler,
    "daewoongtheshop": DaewoongTheShopCrawler,
    "dapmall":         DapMallCrawler,
    "kdshop":          KDShopCrawler,
    "dspmall":         DspMallCrawler,
    "pharmpaymall":    PharmPayMallCrawler,
    "sunmepharm":      SunmePharmCrawler,
    "dongwhaemall":    DongwhaEmallCrawler,
    "premion":         PremionCrawler,
}

BAROPHARM_PRESET = {
    "name": "바로팜",
    "enabled": True,
    "builtin": True,
    "crawler_type": "baropharm",
    "builtin_id": "baropharm",
    "base_url": "https://www.baropharm.com",
    "requires_login": True,
    "credentials": {"username": "", "password_encrypted": ""},
    "login_config": {
        "login_url": "https://api.baropharm.com/api/rest-auth/login/",
        "login_method": "json_api",
        "login_fields": {"username": "{username}", "password": "{password}"},
        "csrf_selector": None, "csrf_field_name": None,
        "login_check_url": None, "login_check_selector": None, "login_check_text": None,
    },
    "selectors": {
        "search_url_pattern": "https://api-v2.baropharm.com/me/search/products?q={query}",
        "product_list": "", "product_name": "", "product_price": "",
        "product_link": "", "product_image": "",
    },
    "extra_config": {},
}

UPHARMMALL_PRESET = {
    "name": "유팜몰",
    "enabled": True,
    "builtin": True,
    "crawler_type": "upharmmall",
    "builtin_id": "upharmmall",
    "base_url": "https://www.upharmmall.co.kr",
    "requires_login": True,
    "credentials": {"username": "", "password_encrypted": ""},
    "login_config": {
        "login_url": "https://www.upharmmall.co.kr/",
        "login_method": "form_post",
        "login_fields": {
            "ctl00$HeaderControl$txtTopUserID": "{username}",
            "ctl00$HeaderControl$txtTopPwd": "{password}",
        },
        "csrf_selector": None, "csrf_field_name": None,
        "login_check_url": None, "login_check_selector": None, "login_check_text": None,
    },
    "selectors": {
        "search_url_pattern": "/Search/Search.aspx?keyword={query}",
        "product_list": "", "product_name": "", "product_price": "",
        "product_link": "", "product_image": "",
    },
    "extra_config": {},
}

HMPMALL_PRESET = {
    "name": "한미몰",
    "enabled": True,
    "builtin": True,
    "crawler_type": "hmpmall",
    "builtin_id": "hmpmall",
    "base_url": "https://www.hmpmall.co.kr",
    "requires_login": True,
    "credentials": {"username": "", "password_encrypted": ""},
    "login_config": {
        "login_url": "https://www.hmpmall.co.kr/dwr/call/plaincall/common/Login.execute.dwr",
        "login_method": "custom",
        "login_fields": {"memId": "{username}", "memPw": "{password}"},
        "csrf_selector": None, "csrf_field_name": None,
        "login_check_url": None, "login_check_selector": None, "login_check_text": None,
    },
    "selectors": {
        "search_url_pattern": "/search/searchTwoStepListData.do?productName={query}&skip=1&max=20",
        "product_list": "", "product_name": "", "product_price": "",
        "product_link": "", "product_image": "",
    },
    "extra_config": {},
}

PLATPHARM_PRESET = {
    "name": "플랫팜",
    "enabled": True,
    "builtin": True,
    "crawler_type": "platpharm",
    "builtin_id": "platpharm",
    "base_url": "https://www.platpharm.co.kr",
    "requires_login": True,
    "credentials": {"username": "", "password_encrypted": ""},
    "login_config": {
        "login_url": "https://www.platpharm.co.kr/api/auth/callback/credentials",
        "login_method": "custom",
        "login_fields": {"email": "{username}", "password": "{password}"},
        "csrf_selector": None, "csrf_field_name": None,
        "login_check_url": None, "login_check_selector": None, "login_check_text": None,
    },
    "selectors": {
        "search_url_pattern": "https://api.platpharm.co.kr/v1/customers/search?qs={query}",
        "product_list": "", "product_name": "", "product_price": "",
        "product_link": "", "product_image": "",
    },
    "extra_config": {},
}

SAEROPHARM_PRESET = {
    "name": "새로팜",
    "enabled": True,
    "builtin": True,
    "crawler_type": "saeropharm",
    "builtin_id": "saeropharm",
    "base_url": "https://www.saeropharm.com",
    "requires_login": True,
    "credentials": {"username": "", "password_encrypted": ""},
    "login_config": {
        "login_url": "https://www.saeropharm.com/front/ajax/login/loginCheckAjaxEncrypt.do",
        "login_method": "custom",
        "login_fields": {"userId": "{username}", "userPw": "{password}"},
        "csrf_selector": None, "csrf_field_name": None,
        "login_check_url": None, "login_check_selector": None, "login_check_text": None,
    },
    "selectors": {
        "search_url_pattern": "/w/product/searchProductList.do?mainSchValue={query}",
        "product_list": "", "product_name": "", "product_price": "",
        "product_link": "", "product_image": "",
    },
    "extra_config": {},
}

DESIMONE_PRESET = {
    "name": "드시모네",
    "enabled": True,
    "builtin": True,
    "crawler_type": "desimone",
    "builtin_id": "desimone",
    "base_url": "https://hsaless.cafe24.com",
    "requires_login": True,
    "credentials": {"username": "", "password_encrypted": ""},
    "login_config": {
        "login_url": "https://hsaless.cafe24.com/exec/front/Member/login/",
        "login_method": "custom",
        "login_fields": {"member_id": "{username}", "member_passwd": "{password}"},
        "csrf_selector": "input[name=sLoginKey]", "csrf_field_name": "sLoginKey",
        "login_check_url": None, "login_check_selector": None, "login_check_text": None,
    },
    "selectors": {
        "search_url_pattern": "/product/search.html?keyword={query}",
        "product_list": "", "product_name": "", "product_price": "",
        "product_link": "", "product_image": "",
    },
    "extra_config": {},
}

PHARMNUTRITION_PRESET = {
    "name": "팜뉴트리션",
    "enabled": True,
    "builtin": True,
    "crawler_type": "pharmnutrition",
    "builtin_id": "pharmnutrition",
    "base_url": "https://www.pharmnutrition.co.kr",
    "requires_login": True,
    "credentials": {"username": "", "password_encrypted": ""},
    "login_config": {
        "login_url": "https://www.pharmnutrition.co.kr/bbs/login_check.php",
        "login_method": "custom",
        "login_fields": {"mb_id": "{username}", "mb_password": "{password}"},
        "csrf_selector": None, "csrf_field_name": None,
        "login_check_url": None, "login_check_selector": None, "login_check_text": None,
    },
    "selectors": {
        "search_url_pattern": "/shop/search.php?q={query}",
        "product_list": "", "product_name": "", "product_price": "",
        "product_link": "", "product_image": "",
    },
    "extra_config": {},
}

# ── 기본 내장 사이트 목록 ──
# 프로그램 최초 실행 시 자동으로 등록됩니다.
# 로그인 정보만 사용자가 직접 설정하면 바로 사용 가능.
PHARMSTREET_PRESET = {
    "name": "팜스트리트",
    "enabled": True,
    "builtin": True,
    "crawler_type": "pharmstreet",
    "builtin_id": "pharmstreet",
    "base_url": "https://www.pharm-street.com",
    "requires_login": True,
    "credentials": {"username": "", "password_encrypted": ""},
    "login_config": {
        "login_url": "https://www.pharm-street.com/login?site_inflow_path=SIP001",
        "login_method": "custom",
        "login_fields": {"loginId": "{username}", "password": "{password}"},
        "csrf_selector": None, "csrf_field_name": None,
        "login_check_url": None, "login_check_selector": None, "login_check_text": None,
    },
    "selectors": {
        "search_url_pattern": "/search/searchPage?query={query}&collection=c_goods",
        "product_list": "", "product_name": "", "product_price": "",
        "product_link": "", "product_image": "",
    },
    "extra_config": {},
}

# ── 신규 추가 사이트 (v1.4) ──
# 대웅더샵/동아DAPmall은 아웃바운드 네트워크가 차단된 샌드박스에서 추가되어 실제
# 로그인 요청/응답, 검색 결과 HTML 구조를 직접 확인하지 못했습니다. v2.4에서
# 공유 GenericCrawler 대신 사이트별 전용 클래스(DaewoongTheShopCrawler/
# DapMallCrawler)로 분리했지만, 대웅더샵은 로그인/검색 URL·필드명만 실제 페이지
# 분석으로 확인됐고(아래 주석 참고) 검색 결과 CSS 셀렉터는 여전히 placeholder입니다.
# 동아DAPmall은 이후 DevTools 실캡쳐로 로그인/검색 URL·필드명, 로그인 성공/
# 실패 판별, 검색 결과 상품 li 구조(상품명/가격 셀렉터)까지 전부 검증되어
# DapMallCrawler가 정상 동작합니다 (상세 내용은 클래스 docstring 참고).
# 스마트팜은 로그인/검색/목록 파싱까지 SmartPharmCrawler로,
# 서울약사신협도 사용자가 직접 확인한 스펙으로 CupharmCrawler로 승격되었습니다
# (아래 각 preset과 CUSTOM_CRAWLERS 참고).
#
# ── 대웅더샵: v2.3에서 로그인/검색 요청 형식 일부 확인 (실제 페이지 분석 기준).
#   로그인: POST https://www.shop.co.kr/front/front/api/auth/login
#     필드명 userId / userPwd. 암호화 라이브러리(crypto-js 등) 미탑재로
#     평문 전송 추정(HTTPS 의존). payload가 JSON인지 form-urlencoded인지는
#     미확인 — DaewoongTheShopCrawler는 form-urlencoded로 가정한 값을 쓰며,
#     실패 시 JSON 방식으로 재시도 필요.
#   검색: GET https://the.shop.co.kr/contents/search?searchKey=all&searchVal={query}
#     searchKey 옵션: all(통합)/상품명/제조사/보험코드/상품코드/포함성분/ATC.
#     별도 JSON API 없이 Next.js SSR 풀 페이지 HTML에 상품 리스트(가격/규격/
#     판매사)가 그대로 렌더링됨을 확인했으나, 정확한 CSS 셀렉터는 미확인이라
#     DaewoongTheShopCrawler.search()의 파싱 셀렉터는 여전히 placeholder임 —
#     "사이트 관리 > 수정"에서 실제 값 보정 필요.
#   인증 유지: 로그인 도메인(www.shop.co.kr)과 서비스 도메인(the.shop.co.kr)이
#     달라 `.shop.co.kr` 상위 도메인 쿠키로 세션을 공유하는 SSO 구조로 추정.
DAEWOONG_THESHOP_PRESET = {
    "name": "대웅더샵",
    "enabled": True,
    "builtin": True,
    "builtin_id": "daewoong_theshop",
    "crawler_type": "daewoongtheshop",
    "base_url": "https://the.shop.co.kr",
    "requires_login": True,
    "credentials": {"username": "", "password_encrypted": ""},
    "login_config": {
        "login_url": "https://www.shop.co.kr/front/front/api/auth/login", "login_method": "custom",
        "login_fields": {"userId": "{username}", "userPwd": "{password}"},
        "csrf_selector": None, "csrf_field_name": None,
        "login_check_url": None, "login_check_selector": None, "login_check_text": None,
    },
    "selectors": {
        "search_url_pattern": "/contents/search?searchKey=all&searchVal={query}",
        "product_list": "", "product_name": "", "product_price": "",
        "product_link": "", "product_image": "",
    },
    "extra_config": {},
}

DAPMALL_PRESET = {
    "name": "동아DAPmall",
    "enabled": True,
    "builtin": True,
    "builtin_id": "dapmall",
    "crawler_type": "dapmall",
    "base_url": "https://www.dapmall.com",
    "requires_login": True,
    "credentials": {"username": "", "password_encrypted": ""},
    "login_config": {
        "login_url": "https://www.dapmall.com/auth/login", "login_method": "custom",
        "login_fields": {"siteId": "donga", "userId": "{username}", "userPw": "{password}"},
        "csrf_selector": None, "csrf_field_name": None,
        "login_check_url": None, "login_check_selector": None, "login_check_text": None,
    },
    "selectors": {
        "search_url_pattern": "/prod/search-list/?keywordType=ALL&keyword={query}&keywordMktSeq=",
        "product_list": "li[data-pid]", "product_name": ".prod_name",
        "product_price": ".price .selling strong",
        "product_link": "", "product_image": "img",
    },
    "extra_config": {},
}

CUPHARM_PRESET = {
    "name": "서울약사신협",
    "enabled": True,
    "builtin": True,
    "builtin_id": "cupharm",
    "crawler_type": "cupharm",
    "base_url": "https://www.cupharm.kr",
    "requires_login": True,
    "credentials": {"username": "", "password_encrypted": ""},
    "login_config": {
        "login_url": "https://www.cupharm.kr/member/login_chk.asp",
        "login_method": "custom",
        "login_fields": {"w14_user_id": "{username}", "w14_user_pwd": "{password}"},
        "csrf_selector": None, "csrf_field_name": None,
        "login_check_url": None, "login_check_selector": None, "login_check_text": None,
    },
    "selectors": {
        "search_url_pattern": "/order/order_goods.asp?s_c11_med_nm={query}&s_w11_ven_cd=13528",
        "product_list": "", "product_name": "", "product_price": "",
        "product_link": "", "product_image": "",
    },
    "extra_config": {},
}

# ── 스마트팜: v1.5에서 로그인/검색 요청 형식 확인, v1.6에서 상품 목록 결과
# HTML 구조까지 확인됨 (SmartPharmCrawler로 승격). 상세는 SmartPharmCrawler
# 클래스 docstring 및 search() 참고.
SMARTPHARM_PRESET = {
    "name": "스마트팜",
    "enabled": True,
    "builtin": True,
    "builtin_id": "smartpharm",
    "crawler_type": "smartpharm",
    "base_url": "https://www.smartpharm.co.kr",
    "requires_login": True,
    "credentials": {"username": "", "password_encrypted": ""},
    "login_config": {
        "login_url": "https://www.smartpharm.co.kr/Login/Login.asp",
        "login_method": "custom",
        "login_fields": {"UserID": "{username}", "UserPW": "{password}"},
        "csrf_selector": None, "csrf_field_name": None,
        "login_check_url": None, "login_check_selector": None, "login_check_text": None,
    },
    "selectors": {
        "search_url_pattern": "/Goods/Goods_List.asp?ctg=&cmp=&TopSearchKey={query}&TopSearchGubun=1&TopSearch_MakeCmp=&TopSearch_CMP_NUM=0002&pdnum=&TopSearchsCtg1=",
        "product_list": "", "product_name": "", "product_price": "",
        "product_link": "", "product_image": "",
    },
    "extra_config": {},
}

# ── 광동몰: v7.1에서 실계정 DevTools 캡처로 로그인/검색/상세(재고) 구조 확인.
# 상세는 KDShopCrawler 클래스 docstring 참고.
KDSHOP_PRESET = {
    "name": "광동몰",
    "enabled": True,
    "builtin": True,
    "builtin_id": "kdshop",
    "crawler_type": "kdshop",
    "base_url": "https://kdshop.co.kr",
    "requires_login": True,
    "credentials": {"username": "", "password_encrypted": ""},
    "login_config": {
        "login_url": "https://kdshop.co.kr/member/login_act.do",
        "login_method": "custom",
        "login_fields": {"id": "{username}", "xpw": "{password}"},
        "csrf_selector": None, "csrf_field_name": None,
        "login_check_url": None, "login_check_selector": None, "login_check_text": None,
    },
    "selectors": {
        "search_url_pattern": "/goods/category.do?stype=all&sword={query}",
        "product_list": "", "product_name": "", "product_price": "",
        "product_link": "", "product_image": "",
    },
    "extra_config": {},
}

DSPMALL_PRESET = {
    "name": "동성몰",
    "enabled": True,
    "builtin": True,
    "builtin_id": "dspmall",
    "crawler_type": "dspmall",
    "base_url": "https://www.dspmall.kr",
    "requires_login": True,
    "credentials": {"username": "", "password_encrypted": ""},
    "login_config": {
        "login_url": "https://www.dspmall.kr/member/login_ps.php",
        "login_method": "custom",
        "login_fields": {"loginId": "{username}", "loginPwd": "{password}"},
        "csrf_selector": None, "csrf_field_name": None,
        "login_check_url": None, "login_check_selector": None, "login_check_text": None,
    },
    "selectors": {
        "search_url_pattern": "/goods/goods_search.php?keyword={query}",
        "product_list": "", "product_name": "", "product_price": "",
        "product_link": "", "product_image": "",
    },
    "extra_config": {},
}

PHARMPAYMALL_PRESET = {
    "name": "팜페이몰",
    "enabled": True,
    "builtin": True,
    "builtin_id": "pharmpaymall",
    "crawler_type": "pharmpaymall",
    "base_url": "https://www.pharmpaymall.com",
    "requires_login": True,
    "credentials": {"username": "", "password_encrypted": ""},
    "login_config": {
        "login_url": "https://www.pharmpaymall.com/loginChk.json",
        "login_method": "custom",
        "login_fields": {"userid": "{username}", "userpwd": "{password}"},
        "csrf_selector": None, "csrf_field_name": None,
        "login_check_url": None, "login_check_selector": None, "login_check_text": None,
    },
    "selectors": {
        "search_url_pattern": "/usr/UPT/UPT001R1.json",
        "product_list": "", "product_name": "", "product_price": "",
        "product_link": "", "product_image": "",
    },
    "extra_config": {},
}

# ── 선미약품: v11.2에서 추가. 로그인은 공개 페이지·실요청으로 확인, 검색 결과
# 구조는 Order.js/style.css로 추정(실계정 캡처 전). 상세는 SunmePharmCrawler 참고.
SUNMEPHARM_PRESET = {
    "name": "선미약품",
    "enabled": True,
    "builtin": True,
    "builtin_id": "sunmepharm",
    "crawler_type": "sunmepharm",
    "base_url": "http://sunmepharm.com",
    "requires_login": True,
    "credentials": {"username": "", "password_encrypted": ""},
    "login_config": {
        "login_url": "http://sunmepharm.com/Common/Certify/Login.asp",
        "login_method": "custom",
        "login_fields": {"tx_id": "{username}", "tx_pw": "{password}"},
        "csrf_selector": None, "csrf_field_name": None,
        "login_check_url": None, "login_check_selector": None, "login_check_text": None,
    },
    "selectors": {
        "search_url_pattern": "/Service/Order/Order.asp?tx_physic={query}",
        "product_list": "", "product_name": "", "product_price": "",
        "product_link": "", "product_image": "",
    },
    "extra_config": {},
}

# ── 동화eMall: v11.5에서 추가. 로그인·검색 API와 응답 필드는 실계정으로 확인
# (2026-11-27). 상세는 DongwhaEmallCrawler 참고.
DONGWHAEMALL_PRESET = {
    "name": "동화eMall",
    "enabled": True,
    "builtin": True,
    "builtin_id": "dongwhaemall",
    "crawler_type": "dongwhaemall",
    "base_url": "https://www.dw1897.co.kr/emall",
    "requires_login": True,
    "credentials": {"username": "", "password_encrypted": ""},
    "login_config": {
        "login_url": "https://www.dw1897.co.kr/emall/proxy/logimax/auth/login",
        "login_method": "custom",
        "login_fields": {"coakey": "USER_CO_LOGIN_R_001", "IN_USER_ID": "{username}",
                         "IN_PASSWD": "{password}", "IN_DEVICE": "D"},
        "csrf_selector": None, "csrf_field_name": None,
        "login_check_url": None, "login_check_selector": None, "login_check_text": None,
    },
    "selectors": {
        "search_url_pattern": "",
        "product_list": "", "product_name": "", "product_price": "",
        "product_link": "", "product_image": "",
    },
    "extra_config": {},
}

# ── GC 프리미온: v11.6에서 추가. 로그인·검색 API와 AES 암호화 방식은 실계정으로
# 확인(2026-11-27). 상세는 PremionCrawler 참고.
PREMION_PRESET = {
    "name": "GC 프리미온",
    "enabled": True,
    "builtin": True,
    "builtin_id": "premion",
    "crawler_type": "premion",
    "base_url": "https://premion.gccorp.com",
    "requires_login": True,
    "credentials": {"username": "", "password_encrypted": ""},
    "login_config": {
        "login_url": "https://premion.gccorp.com/api/base/auth/login",
        "login_method": "custom",
        "login_fields": {},
        "csrf_selector": None, "csrf_field_name": None,
        "login_check_url": None, "login_check_selector": None, "login_check_text": None,
    },
    "selectors": {
        "search_url_pattern": "",
        "product_list": "", "product_name": "", "product_price": "",
        "product_link": "", "product_image": "",
    },
    "extra_config": {},
}

BUILTIN_SITES = [
    BAROPHARM_PRESET,
    UPHARMMALL_PRESET,
    HMPMALL_PRESET,
    PLATPHARM_PRESET,
    SAEROPHARM_PRESET,
    PHARMNUTRITION_PRESET,
    DESIMONE_PRESET,
    PHARMSTREET_PRESET,
    DAEWOONG_THESHOP_PRESET,
    DAPMALL_PRESET,
    CUPHARM_PRESET,
    SMARTPHARM_PRESET,
    KDSHOP_PRESET,
    DSPMALL_PRESET,
    PHARMPAYMALL_PRESET,
    SUNMEPHARM_PRESET,
    DONGWHAEMALL_PRESET,
    PREMION_PRESET,
]

def create_crawler(sc):
    ct = sc.get("crawler_type", "generic")
    if ct == "demo": return DemoCrawler(sc)
    if ct in CUSTOM_CRAWLERS: return CUSTOM_CRAWLERS[ct](sc)
    return GenericCrawler(sc)


def _query_tokens(query: str) -> list:
    """검색어 → 단어 목록 (v13.0). 공백·구분 기호와 한글↔숫자 경계에서 나눔.
    예) "타이레놀 500" → ["타이레놀", "500"], "타이레놀500" → ["타이레놀", "500"]"""
    q = re.sub(r"(?<=[가-힣])(?=\d)|(?<=\d)(?=[가-힣])", " ", query or "")
    return [t for t in re.split(r"[\s\-./·,%]+", q) if t]


def fallback_queries(query: str) -> list:
    """0건일 때 다시 시도할 (검색어, 남길 단어 목록) 후보 (v13.0).
    ① 붙여 쓴 검색어  ② 첫 단어(2글자 이상)로 검색 후 나머지 단어가 상품명에 다 있는 것만"""
    tokens = _query_tokens(query)
    if len(tokens) < 2:
        return []
    out = []
    compact = "".join(tokens)
    if compact != query.strip():
        out.append((compact, []))
    first = tokens[0]
    if len(first) >= 2 and first != compact:
        out.append((first, tokens[1:]))
    return out


def _name_has_all(name: str, words: list) -> bool:
    n = re.sub(r"\s+", "", name or "").lower()
    return all(w.lower() in n for w in words)


async def search_site(sc, query, max_results):
    start = time.time(); crawler = None
    try:
        crawler = create_crawler(sc)
        has_username = bool(sc.get("credentials", {}).get("username"))
        if sc.get("requires_login") and not has_username:
            raise LoginError("로그인 정보 미설정 — '🔑 로그인 설정'에서 계정을 입력하세요")
        if has_username:
            await crawler.login()
        products = await crawler.search(query, max_results)
        used_fallback = ""
        if not products:
            # v13.0: 띄어쓰기 처리 방식이 사이트마다 달라 0건이면 붙여 쓰기 → 첫 단어+필터로 재검색
            for alt, must in fallback_queries(query):
                found = await crawler.search(alt, max_results * 5 if must else max_results)
                if must:
                    found = [p for p in found if _name_has_all(p.name, must)]
                if found:
                    products, used_fallback = found[:max_results], alt
                    break
        # 상대 주소 이미지를 상품 주소(없으면 사이트 주소) 기준 절대 주소로 (v9.0)
        for p in products:
            if p.image_url and not p.image_url.startswith("http"):
                base = p.url if (p.url or "").startswith("http") else (crawler.base_url + "/")
                p.image_url = BaseCrawler.abs_img_url(p.image_url, base)
        cookies = [m for m in crawler.session.cookie_jar] if crawler.session else []
        return SearchResult(sc["name"], query, products, elapsed_sec=round(time.time()-start, 2),
                            img_cookies=cookies, img_sample=crawler.img_sample,
                            fallback_query=used_fallback)
    except Exception as e:
        return SearchResult(sc["name"], query, [], error=str(e), elapsed_sec=round(time.time()-start, 2))
    finally:
        if crawler: await crawler.close()

# ═══════════════════════════════════════════════════════════════
# 4-1. 이미지 없는 상품 → 약학정보원·드럭인포 이미지 (v10.0)
# ═══════════════════════════════════════════════════════════════
_UNIT_RE = r"\d+(?:\.\d+)?\s*(?:mg|g|ml|l|c|t|정|캡슐|포|병|개|매|밀리|그램|리터)"


def product_name_key(name: str) -> str:
    """상품명 비교 키: 괄호·규격·구분자 뒤를 떼고 한글/영문/숫자만.
    예) "모드콜에스연질캡슐-(10C)종합감기::특가", "모드콜에스연질캡슐 /PTP (200밀리그램(10캡슐))"
        → "모드콜에스연질캡슐" """
    n = name or ""
    for _ in range(2):  # 중첩 괄호 "(200밀리그램(10캡슐))"
        n = re.sub(r"\([^()]*\)|\[[^\[\]]*\]", " ", n)
    n = re.split(r"[-/:,]|\s\d|" + _UNIT_RE, n, flags=re.I)[0]
    return re.sub(r"[^0-9a-z가-힣]", "", n.lower())


def product_name_terms(name: str) -> list:
    """외부 검색어 후보: 상품명 키, 그리고 앞에 짧은 제조사 약칭이 붙은 이름이면 그걸 뗀 키
    (예: "종근 모드콜노즈시럽/100ml" → ["종근모드콜노즈시럽", "모드콜노즈시럽"])"""
    terms = [product_name_key(name)]
    parts = (name or "").split(None, 1)
    if len(parts) == 2 and len(parts[0]) <= 3:
        alt = product_name_key(parts[1])
        if len(alt) >= 3 and alt not in terms:
            terms.append(alt)
    return [t for t in terms if len(t) >= 3]


def product_variant_tags(name: str) -> set:
    """괄호 안의 숫자 없는 구분 표시(맛·용도 등) — 예: "쏠라씨(블루베리) (2g*80T)" → {"블루베리"},
    "모드콜노즈시럽(소아용) 5ml" → {"소아용"}. 같은 이름 후보 중 이미지 고를 때 우선순위용"""
    return {re.sub(r"\s+", "", t).lower() for t in re.findall(r"\(([^()\d]+)\)", name or "")}


def name_match_score(a: str, b: str) -> float:
    """두 상품명 키의 일치도: 같으면 1.0, 한쪽이 다른 쪽에 포함되고(짧은 쪽 3자 이상)
    길이 비율 0.7 이상이면 그 비율(예: "모드콜에스연질"↔"모드콜에스연질캡슐" 0.78,
    "쏠라씨"↔"쏠라씨정" 0.75 — v10.1에서 4자→3자), 아니면 0. "모드콜"↔"모드콜시럽"(0.6)은 불일치"""
    if not a or not b:
        return 0.0
    if a == b:
        return 1.0
    short, long_ = sorted((a, b), key=len)
    if len(short) >= 3 and short in long_ and len(short) / len(long_) >= 0.7:
        return len(short) / len(long_)
    return 0.0


# ── 결과 표의 품명/용량/단위당 가격 (v14.0) ──
# 함량(mg 등)은 품명에 남기고, 용량은 포장당 개수·부피만 다룸
_STRENGTH_UNITS = r"mg|mcg|㎎|㎍|μg|iu|밀리그램|밀리그람|마이크로그램|마이크로그람|%"
_MEASURE_UNITS = {  # 부피·무게: (표시 단위, 배수)
    "ml": ("ml", 1), "㎖": ("ml", 1), "cc": ("ml", 1), "밀리리터": ("ml", 1), "밀리": ("ml", 1),
    "l": ("ml", 1000), "ℓ": ("ml", 1000), "리터": ("ml", 1000),
    "g": ("g", 1), "그램": ("g", 1), "그람": ("g", 1), "kg": ("g", 1000),
}
_DOSE_UNITS = {  # 낱개로 세는 단위
    "정": "정", "정입": "정", "t": "정", "tab": "정", "캡슐": "캡슐", "캅셀": "캡슐", "c": "캡슐",
    "cap": "캡슐", "caps": "캡슐", "포": "포", "포입": "포", "p": "P", "pcs": "개", "매": "매", "매입": "매",
    "환": "환", "앰플": "앰플", "바이알": "바이알", "켤레": "켤레", "롤": "롤",
}
_BOX_UNITS = {  # 용기·묶음 단위 — 다른 단위가 없을 때만 개수로 씀
    "개": "개", "개입": "개", "ea": "개", "병": "병", "통": "통", "관": "관", "튜브": "튜브",
    "팩": "팩", "박스": "박스", "box": "박스",
}
_ALL_UNITS = "|".join([_STRENGTH_UNITS] + sorted((*_MEASURE_UNITS, *_DOSE_UNITS, *_BOX_UNITS),
                                                 key=len, reverse=True))
_QTY_ONE = r"\d[\d,]*(?:\.\d+)?\s*(?:" + _ALL_UNITS + r")(?![a-z가-힣])"
# 수량 하나 또는 곱·나눗셈으로 이어진 수량("30ml x 5병", "10T*10", "5mg/100mg", "30정/병").
# 앞이 영문·숫자면 제외 — "비타민B12정", "큐텐Q10캡슐"의 숫자는 용량이 아님
_QTY_RE = re.compile(r"(?<![a-z\d.,])" + _QTY_ONE +
                     r"(?:\s*[x×*/]\s*(?:" + _QTY_ONE + r"|\d+(?![\da-z가-힣.])))*"
                     r"(?:\s*/\s*(?:" + "|".join(_BOX_UNITS) + r")(?![a-z가-힣]))?", re.I)
_PART_RE = re.compile(r"([x×*/]?)\s*(\d[\d,]*(?:\.\d+)?)\s*(" + _ALL_UNITS + r")?(?![a-z가-힣])", re.I)
_STRENGTH_UNIT_RE = re.compile(_STRENGTH_UNITS, re.I)


@dataclass
class _Qty:
    """글자에서 찾은 수량 하나. total·unit은 포장 수량(함량뿐이면 total 0), rest는 함께 적힌 함량"""
    start: int
    end: int
    total: float = 0
    unit: str = ""
    label: str = ""
    rank: int = 9        # 0 낱개 / 1 부피·무게 / 2 용기 / 3 "1개"·"1박스" / 9 포장 수량 아님
    rest: str = ""
    bonus: bool = False  # "10정+2정"처럼 덤이 붙어 전체 개수가 불확실


def _parse_quantity(text: str, m) -> _Qty:
    parts = [(op, float(n.replace(",", "")), (u or "").lower(), (n + (u or "")))
             for op, n, u in _PART_RE.findall(m.group())]
    q = _Qty(m.start(), m.end())
    strength = [x for x in parts if _STRENGTH_UNIT_RE.fullmatch(x[2])]
    dose = [x for x in parts if x[2] in _DOSE_UNITS]
    measure = [x for x in parts if x[2] in _MEASURE_UNITS]
    box = [x for x in parts if x[2] in _BOX_UNITS]
    if dose:
        first, unit, scale, q.rank = dose[0], _DOSE_UNITS[dose[0][2]], 1, 0
        q.rest = "/".join(x[3] for x in strength + measure)   # "2g*80T"의 2g은 1정 함량
        skip = strength + measure
    elif strength:                                            # "500mg", "5mg/100mg", "200mg/5ml"
        q.rest = m.group().strip()
        return q
    elif measure:
        first, q.rank, skip = measure[0], 1, []
        unit, scale = _MEASURE_UNITS[first[2]]
    else:
        first, unit, scale, q.rank, skip = box[0], _BOX_UNITS[box[0][2]], 1, 2, []
    total, multiplied = scale, False
    for x in parts:
        if x in skip or (x[0] == "/" and x is not first):     # "30정/1병"의 1병은 곱하지 않음
            continue
        total *= x[1]
        multiplied = multiplied or (x is not first and x[1] != 1)
    q.total, q.unit = total, unit
    q.label = f"{total:,g}{unit}" if multiplied and total < 1e6 else first[3]
    if q.rank in (0, 2) and total == 1:
        q.rank = 3
    q.bonus = bool(re.match(r"\s*\+\s*\d", text[m.end():]) or re.search(r"\d\S*\s*\+\s*$", text[:m.start()]))
    return q


def _find_quantities(text: str) -> list:
    """글자에서 수량을 나온 순서대로 찾음. "오메가3정"처럼 한글에 바로 붙은 한 자리 숫자는 이름으로 봄"""
    return [_parse_quantity(text, m) for m in _QTY_RE.finditer(text)
            if not (re.fullmatch(r"\d\s*(?:정|캡슐|캅셀|t|c|p)", m.group(), re.I)
                    and re.search(r"[가-힣]$", text[:m.start()]))]


def _strength_key(text: str) -> str:
    t = re.sub(r"[\s,]+", "", text.lower())
    t = re.sub(r"밀리그[램람]|㎎", "mg", t)
    return re.sub(r"마이크로그[램람]|㎍|μg", "mcg", t)


def split_name_spec(p: Product) -> tuple:
    """상품을 결과 표의 (품명, 용량, 단위당 가격)으로 나눔. 모르는 값은 "-".
    용량은 포장당 개수·부피만("10정", "100ml", "10T*10"→"100정"), 함량(650mg 등)은 품명에 표시.
    사이트가 준 규격(unit_price, 없으면 extra_info["규격"])을 먼저 보고 없으면 상품명에서 찾음."""
    name = re.sub(r"\s+", " ", p.name or "").strip()
    spec = re.sub(r"\s+", " ", str(p.unit_price or p.extra_info.get("규격") or "")).strip()
    in_name, in_spec = _find_quantities(name), _find_quantities(spec)
    packs = [q for q in in_spec + in_name if q.total > 0]
    pack = min(packs, key=lambda q: q.rank) if packs else None

    # 품명: 용량 열로 옮긴 수량을 빼고, 함량은 한 번만 남김
    out, pos, seen = [], 0, set()
    for q in in_name:
        text = name[q.start:q.end]
        same = pack and not q.bonus and (q.total, q.unit) == (pack.total, pack.unit)
        if same or (pack and q.rank == 3 and pack.rank < 3):
            text = q.rest
        if q.rest:
            key = _strength_key(q.rest)
            if key in seen:
                text = "" if text == q.rest else text
            seen.add(key)
        out += [name[pos:q.start], text]
        pos = q.end
    title = "".join(out) + name[pos:]
    if pack:
        title = re.sub(r"\(\s*(?:" + "|".join(_BOX_UNITS) + r")\s*\)", "", title, flags=re.I)
    for _ in range(3):  # 수량을 빼고 남은 빈 괄호 "(200mg())"
        title = re.sub(r"\(\s*[/,*]?\s*\)|\[\s*\]", "", title)
    title = re.sub(r"\s+", " ", title)
    title = re.sub(r"\(\s+", "(", re.sub(r"\s+\)", ")", title)).strip(" /,-*")
    if not re.search(r"[a-z가-힣]", title, re.I):
        title = name
    for q in in_spec:  # 규격에만 적힌 함량은 품명 뒤에 붙임
        if q.rest and _strength_key(q.rest) not in _strength_key(title):
            title += f" {q.rest}"

    if not pack:
        return title, "-", "-"
    per = "-"
    if p.price > 0 and not pack.bonus:
        v = p.price / pack.total
        per = f"₩{v:,.0f}/{pack.unit}" if v >= 100 else f"₩{v:,.1f}/{pack.unit}".replace(".0/", "/")
    return title, pack.label, per


def _natural_key(text: str) -> list:
    """숫자를 크기로 비교하는 정렬 키 ("30정" < "100정")"""
    return [float(t) if i % 2 else t
            for i, t in enumerate(re.split(r"(\d+(?:\.\d+)?)", text.replace(",", "").lower()))]


IMAGE_LOOKUP_CACHE_PATH = Path(__file__).parent / "image_lookup_cache.json"


class DrugImageFinder:
    """상품명으로 약학정보원(health.kr) → 드럭인포(druginfo.co.kr) 순서로 제품 이미지를 찾음.
    둘 다 로그인 없이 공개 검색 가능(2026-10 실측).

    약학정보원: GET https://www.health.kr/api/searchDrug?page=1&limit=20&drugName=<이름>
      — 사이트 JS(검색 결과 페이지, 파라미터 키 drug_name→"drugName")로 확인. JSON
      items[].drug_name / pack_img(포장 사진, common.health.kr/.../pack_img/P_*.jpg) /
      drug_pic(낱알 사진, .../sb_photo/big3/*.jpg). 포장 사진을 우선 사용.
    드럭인포: GET https://druginfo.co.kr/search2/search.aspx?q=<EUC-KR 이름> (EUC-KR 페이지)
      — 결과 행의 <a class="pro-img-link" title="제품명 규격">pid,파일명</a>를 사이트 JS
      (di-search2: img.src = '//www.druginfo.co.kr/drugimg/' + 파일명)대로 조합.
      www 없는 druginfo.co.kr/drugimg/ 도 같은 이미지(200)이며 www는 접속이 불안정해 이쪽
      사용. 이미지 없는 제품은 파일명이 nothing.gif.
    결과(없음 포함)는 image_lookup_cache.json에 캐시(찾음 30일, 없음 7일)."""

    HEALTH_KR_API   = "https://www.health.kr/api/searchDrug"
    DRUGINFO_SEARCH = "https://druginfo.co.kr/search2/search.aspx"
    DRUGINFO_IMG    = "https://druginfo.co.kr/drugimg/"
    HIT_DAYS, MISS_DAYS = 30, 7
    DRUGINFO_ROW_RE = re.compile(r'<a class="pro-img-link" title="([^"]*)"[^>]*>\s*\d+,([^<\s]+)\s*</a>')

    def __init__(self, path: Path = IMAGE_LOOKUP_CACHE_PATH):
        self.path = path
        try:
            self.cache = json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            self.cache = {}

    def cached(self, key: str):
        """캐시된 (URL, 출처) — URL ""는 '찾아봤지만 없음'. 캐시가 없거나 만료면 None"""
        e = self.cache.get(key)
        if not isinstance(e, dict):
            return None
        days = self.HIT_DAYS if e.get("url") else self.MISS_DAYS
        if time.time() - e.get("ts", 0) > days * 86400:
            return None
        return e.get("url", ""), e.get("src", "")

    def save(self):
        try:
            self.path.write_text(json.dumps(self.cache, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    @staticmethod
    def _best(key: str, candidates) -> str:
        """(제품명, 이미지 URL) 후보 중 상품명 키가 가장 잘 맞는 이미지"""
        best_url, best_score = "", 0.0
        for name, url in candidates:
            score = name_match_score(key, product_name_key(name))
            if url and score > best_score:
                best_url, best_score = url, score
        return best_url

    async def _health_kr(self, session, key: str) -> str:
        params = {"page": "1", "limit": "20", "drugName": key}
        async with session.get(self.HEALTH_KR_API, params=params,
                               headers={"Referer": "https://www.health.kr/searchResult"}) as resp:
            if resp.status != 200:
                return ""
            data = await resp.json(content_type=None)
        items = (data.get("items") or []) if isinstance(data, dict) else []
        return self._best(key, [(it.get("drug_name") or "", it.get("pack_img") or it.get("drug_pic") or "")
                                for it in items if isinstance(it, dict)])

    async def _druginfo(self, session, key: str) -> str:
        url = f"{self.DRUGINFO_SEARCH}?q={quote(key.encode('cp949', 'ignore'))}"
        async with session.get(url, headers={"Referer": "https://druginfo.co.kr/"}) as resp:
            if resp.status != 200:
                return ""
            html = (await resp.read()).decode("cp949", errors="replace")
        return self._best(key, [(title, "" if fname.startswith("nothing") else self.DRUGINFO_IMG + fname)
                                for title, fname in self.DRUGINFO_ROW_RE.findall(html)])

    async def lookup_many(self, keys) -> dict:
        """키마다 약학정보원 → 드럭인포 순으로 찾아 {키: (URL, 출처)} 반환(캐시에도 저장).
        keys는 키 목록 또는 {키: [검색어 후보...]} (product_name_terms)"""
        terms_of = keys if isinstance(keys, dict) else {k: [k] for k in keys}
        sem = asyncio.Semaphore(4)
        headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                                 "Chrome/125.0.0.0 Safari/537.36"}
        out = {}
        async with aiohttp.ClientSession(headers=headers, timeout=aiohttp.ClientTimeout(total=15)) as session:
            async def one(key):
                async with sem:
                    url, src = "", ""
                    for name, fn in (("약학정보원", self._health_kr), ("드럭인포", self._druginfo)):
                        for term in terms_of.get(key) or [key]:
                            try:
                                url = await fn(session, term)
                            except Exception:
                                url = ""
                            if url:
                                break
                        if url:
                            src = name
                            break
                    out[key] = (url, src)
                    self.cache[key] = {"url": url, "src": src, "ts": time.time()}
            await asyncio.gather(*(one(k) for k in terms_of))
        self.save()
        return out


async def search_all(query, config):
    sites = [s for s in config.get("sites", []) if s.get("enabled", True)]
    if not sites: return []
    mx = config.get("settings", {}).get("max_results_per_site", 10)
    return list(await asyncio.gather(*[search_site(s, query, mx) for s in sites]))


# ═══════════════════════════════════════════════════════════════
# 5. GUI 애플리케이션
# ═══════════════════════════════════════════════════════════════

class App(tk.Tk):
    """메인 윈도우"""

    # ── 색상 테마 ──
    BG       = "#f4f6fb"
    BG2      = "#e3e8f0"
    BG3      = "#d6e2f5"
    ACCENT   = "#e94560"
    ACCENT2  = "#bccdeb"
    TEXT     = "#1f2a3d"
    TEXT2    = "#667085"
    GREEN    = "#12a37b"
    YELLOW   = "#c77c02"
    CARD_BG  = "#ffffff"
    ENTRY_BG = "#ffffff"
    BORDER   = "#cfd6e2"
    SOLDOUT  = "#a3acba"

    # 결과창 썸네일
    THUMB_SIZE      = 48
    MAX_IMG_BYTES   = 8 * 1024 * 1024
    ROW_H           = 32
    ROW_H_WITH_IMG  = 56

    def __init__(self):
        super().__init__()
        self.title(f"도매 최저가 비교 v{__version__}")
        self.geometry("960x700")
        self.minsize(800, 600)
        self.configure(bg=self.BG)
        self.config_data = load_config()
        self._all_products = []
        self._last_query = ""
        self._last_errors = []
        self._sort_col = None
        self._sort_asc = True
        self._ctx_last_cell = ""
        self._ctx_last_row  = None
        self._thumb_cache = {}      # 이미지 URL → PhotoImage (실패 시 None)
        self._thumb_pending = set() # 받는 중인 URL
        self._thumb_rows = {}       # 이미지 URL → 현재 표의 iid 목록
        self._thumb_fail = {}       # 이미지 URL → 실패 사유 (진단용, v9.0)
        self._site_img_cookies = {} # 사이트명 → 검색 세션 쿠키 (로그인 필요한 이미지용)
        self._site_img_sample = {}  # 사이트명 → 첫 상품 원본 (진단 파일용)
        self._img_diag_path = ""    # 마지막 이미지 진단 파일 경로
        self._img_borrow = {}       # _all_products 인덱스 → (대체 이미지 URL, 출처 사이트) (v10.0)
        self._img_finder = DrugImageFinder()  # 약학정보원·드럭인포 이미지 검색 (v10.0)
        self._ext_pending = set()   # 검색 중인 상품명 키
        self._status_base = ""

        # tk 입력 위젯 공통 테두리 (밝은 배경에서 입력칸 구분)
        for w in ("Entry", "Text"):
            self.option_add(f"*{w}.highlightThickness", 1)
            self.option_add(f"*{w}.highlightBackground", self.BORDER)
            self.option_add(f"*{w}.highlightColor", self.ACCENT)
        for w in ("Radiobutton", "Checkbutton"):
            self.option_add(f"*{w}.highlightThickness", 0)

        # 스타일
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure(".", background=self.BG, foreground=self.TEXT, font=("맑은 고딕", 10))
        style.configure("TNotebook", background=self.BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=self.BG2, foreground=self.TEXT2,
                         padding=[18, 8], font=("맑은 고딕", 10, "bold"))
        style.map("TNotebook.Tab",
                  background=[("selected", self.BG3)],
                  foreground=[("selected", self.TEXT)])
        style.configure("TFrame", background=self.BG)
        style.configure("Card.TFrame", background=self.CARD_BG)
        style.configure("TLabel", background=self.BG, foreground=self.TEXT)
        style.configure("Card.TLabel", background=self.CARD_BG, foreground=self.TEXT)
        style.configure("Sub.TLabel", background=self.BG, foreground=self.TEXT2, font=("맑은 고딕", 9))
        style.configure("Title.TLabel", font=("맑은 고딕", 13, "bold"), foreground=self.TEXT, background=self.BG)
        style.configure("Big.TLabel", font=("맑은 고딕", 22, "bold"), foreground=self.ACCENT, background=self.BG)
        style.configure("Accent.TButton", background=self.ACCENT, foreground="white", font=("맑은 고딕", 10, "bold"), padding=[16, 8])
        style.map("Accent.TButton", background=[("active", "#c73a52")])
        style.configure("Green.TButton", background=self.GREEN, foreground="white", font=("맑은 고딕", 10, "bold"), padding=[12, 6])
        style.map("Green.TButton", background=[("active", "#0e8a68")])
        style.configure("Flat.TButton", background=self.BG3, foreground=self.TEXT, padding=[10, 6])
        style.map("Flat.TButton", background=[("active", self.ACCENT2)])
        style.configure("Danger.TButton", background="#c0392b", foreground="white", padding=[10, 6])
        style.map("Danger.TButton", background=[("active", "#e74c3c")])
        style.configure("Treeview", background=self.CARD_BG, foreground=self.TEXT, fieldbackground=self.CARD_BG,
                         rowheight=32, font=("맑은 고딕", 10))
        style.configure("Treeview.Heading", background=self.BG3, foreground=self.TEXT, font=("맑은 고딕", 10, "bold"))
        style.map("Treeview", background=[("selected", self.BG3)], foreground=[("selected", self.TEXT)])
        style.configure("Results.Treeview", rowheight=self.ROW_H)
        style.configure("TScrollbar", background=self.BG2, troughcolor=self.BG, bordercolor=self.BORDER,
                         arrowcolor=self.TEXT2)
        style.map("TScrollbar", background=[("active", self.BG3)])

        self._build_ui()
        self._fit_window()

    def _fit_window(self):
        """첫 실행 창 크기를 결과 표 열이 잘리지 않는 너비로 맞추고 화면 가운데에 띄움 (v11.0).
        필요한 너비는 실제 배치된 위젯의 요청 크기(열 너비 합 + 여백 + 스크롤바)로 계산 —
        Windows 배율(125%·150%)에서 글꼴이 커져도 그대로 맞음. 이미지 열을 숨긴 상태로
        시작해도 나중에 켤 수 있으니 이미지 열 너비까지 포함. 화면보다 크면 화면에 맞춤
        (이때는 하단 가로 스크롤바로 이동)."""
        self.update_idletasks()
        need_w = self.winfo_reqwidth()
        if not self.show_images:
            need_w += self.tree.column("#0", "width")
        screen_w, screen_h = self.winfo_screenwidth(), self.winfo_screenheight()
        w = min(max(960, need_w + 4), screen_w - 40)
        h = min(700, screen_h - 80)
        x = max(0, (screen_w - w) // 2)
        y = max(0, (screen_h - h) // 3)
        self.geometry(f"{w}x{h}+{x}+{y}")

    # ────────────────────────────────
    # UI 구성
    # ────────────────────────────────
    def _build_ui(self):
        # 상단 헤더
        header = tk.Frame(self, bg=self.BG, height=60)
        header.pack(fill="x", padx=20, pady=(15, 5))
        header.pack_propagate(False)
        tk.Label(header, text="🏪 도매 최저가 비교", font=("맑은 고딕", 18, "bold"),
                 bg=self.BG, fg=self.TEXT).pack(side="left")
        tk.Label(header, text=f"v{__version__}  |  암호화: {cred_mgr.method}",
                 font=("맑은 고딕", 9), bg=self.BG, fg=self.TEXT2).pack(side="right")

        # 탭
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill="both", expand=True, padx=15, pady=5)

        self._build_search_tab()
        self._build_favorites_tab()
        self._build_sites_tab()
        self._build_memo_tab()
        self._build_settings_tab()

    # ──────── 검색 탭 ────────
    def _build_search_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  🔍 검색  ")

        # 검색 바
        bar = tk.Frame(tab, bg=self.BG)
        bar.pack(fill="x", padx=20, pady=(20, 10))

        # v11.1: 버튼·옵션을 오른쪽부터 먼저 배치하고 검색창을 마지막에 배치 — pack은 공간이
        # 모자라면 나중에 배치한 위젯부터 줄이므로, 창이 좁아지면 검색창만 줄고 버튼은 안 잘림
        # (v11.0까지는 왼쪽부터 순서대로 배치해 약 980px 미만에서 "검색" 버튼이 잘렸음)
        tk.Label(bar, text="검색어", font=("맑은 고딕", 10, "bold"), bg=self.BG, fg=self.TEXT).pack(side="left", padx=(0, 8))
        self.search_var = tk.StringVar()

        ttk.Button(bar, text="🔍 검색", style="Accent.TButton", command=self._do_search).pack(side="right")

        # 이미지 보이기/숨기기 — 결과 표 썸네일 열 토글 (재검색 없이 즉시 적용)
        self.show_images = self.config_data.get("settings", {}).get("show_images", True)
        self.img_btn = ttk.Button(bar, style="Flat.TButton", command=self._on_toggle_images)
        self.img_btn.pack(side="right", padx=(0, 10))

        # 품절 제외 — 검색 결과에서 재고 없는 상품 숨김 (재검색 없이 즉시 적용)
        self.hide_soldout_var = tk.BooleanVar(
            value=self.config_data.get("settings", {}).get("hide_soldout", False))
        tk.Checkbutton(bar, text="품절 제외", variable=self.hide_soldout_var,
                       command=self._on_toggle_soldout,
                       bg=self.BG, fg=self.TEXT, selectcolor=self.BG3, activebackground=self.BG,
                       activeforeground=self.TEXT, font=("맑은 고딕", 9)).pack(side="right", padx=(0, 10))

        self.sort_var = tk.StringVar(value="price")
        sort_frame = tk.Frame(bar, bg=self.BG)
        sort_frame.pack(side="right", padx=(0, 10))
        tk.Label(sort_frame, text="정렬", font=("맑은 고딕", 9), bg=self.BG, fg=self.TEXT2).pack(side="left")
        for txt, val in [("가격", "price"), ("이름", "name")]:
            tk.Radiobutton(sort_frame, text=txt, variable=self.sort_var, value=val,
                           bg=self.BG, fg=self.TEXT, selectcolor=self.BG3, activebackground=self.BG,
                           activeforeground=self.TEXT, font=("맑은 고딕", 9)).pack(side="left")

        # 검색창: 남는 폭을 모두 차지하고, 창이 좁으면 가장 먼저 줄어듦
        entry = tk.Entry(bar, textvariable=self.search_var, font=("맑은 고딕", 13),
                         bg=self.ENTRY_BG, fg=self.TEXT, insertbackground=self.TEXT,
                         relief="flat", width=12)
        entry.pack(side="left", fill="x", expand=True, ipady=8, padx=(0, 10))
        entry.bind("<Return>", lambda e: self._do_search())

        # 상태 바
        self.status_var = tk.StringVar(value="검색어를 입력하고 Enter 또는 검색 버튼을 누르세요")
        tk.Label(tab, textvariable=self.status_var, bg=self.BG, fg=self.TEXT2,
                 font=("맑은 고딕", 9), anchor="w", justify="left",
                 wraplength=900).pack(fill="x", padx=20)

        # 사이트별 결과 건수 — 0건/오류인 사이트를 검색할 때마다 바로 확인 가능
        self.site_status_var = tk.StringVar(value="")
        tk.Label(tab, textvariable=self.site_status_var, bg=self.BG, fg=self.TEXT2,
                 font=("맑은 고딕", 8), anchor="w", justify="left",
                 wraplength=900).pack(fill="x", padx=20, pady=(2, 0))

        # 결과 요약 카드
        self.summary_frame = tk.Frame(tab, bg=self.BG)
        self.summary_frame.pack(fill="x", padx=20, pady=(5, 5))

        # 결과 테이블
        tree_frame = tk.Frame(tab, bg=self.BG)
        tree_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))

        # v14.0: 사진(#0) / 품명 / 용량 / 가격 / 가격/단위 / 플랫폼 / 품절여부
        cols = ("name", "spec", "price", "per_unit", "site", "stock")
        self.tree = ttk.Treeview(tree_frame, columns=cols, show="headings", selectmode="browse",
                                 style="Results.Treeview")
        self.tree.heading("#0", text="사진")
        self.tree.column("#0", width=self.THUMB_SIZE + 24, minwidth=self.THUMB_SIZE + 24,
                         stretch=False, anchor="center")
        self._col_headings = {
            "name": ("품명", 340), "spec": ("용량", 90), "price": ("가격", 90), "per_unit": ("가격/단위", 100),
            "site": ("플랫폼", 100), "stock": ("품절여부", 72),
        }
        for col, (txt, w) in self._col_headings.items():
            self.tree.heading(col, text=txt, command=lambda c=col: self._sort_tree(c))
            anchor = "w" if col == "name" else "e" if col in ("price", "per_unit") else "center"
            # v11.0: 상품명 열만 창 너비에 따라 늘고 줄며(최소 200px), 나머지 열은 폭 고정 —
            # 창이 좁으면 열을 짓눌러 글자를 자르는 대신 하단 가로 스크롤바로 이동
            self.tree.column(col, width=w, anchor=anchor, stretch=(col == "name"),
                             minwidth=180 if col == "name" else 40)

        self.tree.tag_configure("soldout", foreground=self.SOLDOUT)

        self._add_scrollbars(tree_frame, self.tree)

        self.tree.bind("<Double-1>", self._on_tree_double_click)
        self.tree.bind("<Button-3>", self._on_tree_right_click)
        self._apply_image_mode()

        # 우클릭 컨텍스트 메뉴
        self._ctx_menu = tk.Menu(self, tearoff=0, bg=self.CARD_BG, fg=self.TEXT,
                                  activebackground=self.BG3, activeforeground=self.TEXT,
                                  font=("맑은 고딕", 10))
        self._ctx_menu.add_command(label="📋 셀 내용 복사", command=self._copy_cell)
        self._ctx_menu.add_command(label="⭐ 즐겨찾기 추가", command=self._add_to_favorites)
        self._ctx_menu.add_command(label="🔍 이 상품 사이트에서 검색", command=self._open_product_search)

    @staticmethod
    def _add_scrollbars(frame, tree):
        """표에 세로 스크롤바(오른쪽)와 가로 스크롤바(하단)를 붙임 (v11.0).
        창이 좁아 열이 다 안 보이면 하단 가로 스크롤바로 좌우 이동 — 열이 다 보이면 숨김.
        v10.1까지는 pack 배치라 기본 창 크기(960px)에서 결과 표의 오른쪽 열(재고)이 잘리고
        세로 스크롤바도 창 밖으로 밀려 안 보였음 → grid로 표가 남은 공간만 차지하게 함."""
        vsb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
        hsb = ttk.Scrollbar(frame, orient="horizontal", command=tree.xview)

        def xset(first, last):
            if float(first) <= 0.0 and float(last) >= 1.0:
                hsb.grid_remove()
            else:
                hsb.grid()
            hsb.set(first, last)

        tree.configure(yscrollcommand=vsb.set, xscrollcommand=xset)
        tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

    # ──────── 즐겨찾기 탭 ────────
    def _build_favorites_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  ⭐ 즐겨찾기  ")

        # 도구 버튼
        toolbar = tk.Frame(tab, bg=self.BG)
        toolbar.pack(fill="x", padx=20, pady=(15, 10))
        tk.Label(toolbar, text="검색 결과에서 우클릭 → 즐겨찾기 추가로 등록하세요",
                 bg=self.BG, fg=self.TEXT2, font=("맑은 고딕", 9)).pack(side="left")
        ttk.Button(toolbar, text="🗑️ 삭제", style="Danger.TButton",
                   command=self._delete_favorite).pack(side="right")

        # 즐겨찾기 목록
        fav_frame = tk.Frame(tab, bg=self.BG)
        fav_frame.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        fav_cols = ("site", "name", "price", "unit_price", "maker", "added_at")
        self.fav_tree = ttk.Treeview(fav_frame, columns=fav_cols, show="headings",
                                      selectmode="browse")
        for col, txt, w in [
            ("site", "사이트", 90), ("name", "상품명", 320), ("price", "가격", 90),
            ("unit_price", "단가/규격", 100), ("maker", "제조사", 130), ("added_at", "추가일시", 130),
        ]:
            self.fav_tree.heading(col, text=txt)
            self.fav_tree.column(col, width=w, minwidth=40,
                                  anchor="e" if col == "price" else "w")

        self._add_scrollbars(fav_frame, self.fav_tree)
        self.fav_tree.bind("<Double-1>", self._on_fav_double_click)
        self._refresh_favorites()

    def _refresh_favorites(self):
        if not hasattr(self, "fav_tree"):
            return
        self.fav_tree.delete(*self.fav_tree.get_children())
        for i, f in enumerate(self.config_data.get("favorites", [])):
            price_txt = f"₩{f['price']:,}" if f.get("price", 0) > 0 else "-"
            self.fav_tree.insert("", "end", iid=f"f_{i}", values=(
                f.get("site_name", ""), f.get("name", ""),
                price_txt, f.get("unit_price") or "-",
                f.get("maker", ""), f.get("added_at", ""),
            ))

    def _delete_favorite(self):
        sel = self.fav_tree.selection()
        if not sel:
            messagebox.showinfo("알림", "삭제할 항목을 선택하세요")
            return
        iid = sel[0]
        if not iid.startswith("f_"):
            return
        idx = int(iid[2:])
        favs = self.config_data.get("favorites", [])
        if 0 <= idx < len(favs):
            name = favs[idx].get("name", "")[:30]
            if messagebox.askyesno("삭제 확인", f"'{name}'\n즐겨찾기에서 삭제할까요?"):
                favs.pop(idx)
                save_config(self.config_data)
                self._refresh_favorites()

    def _on_fav_double_click(self, event):
        """즐겨찾기 더블클릭 → 해당 사이트에서 상품명 검색"""
        sel = self.fav_tree.selection()
        if not sel:
            return
        iid = sel[0]
        if iid.startswith("f_"):
            idx = int(iid[2:])
            favs = self.config_data.get("favorites", [])
            if 0 <= idx < len(favs):
                f = favs[idx]
                pattern = SITE_SEARCH_PATTERNS.get(f.get("site_name", ""), "")
                url = pattern.replace("{query}", quote(f.get("name", ""))) if pattern else f.get("url", "")
                if url.startswith("http"):
                    webbrowser.open(url)

    # ──────── 사이트 관리 탭 ────────
    def _build_sites_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  📋 사이트 관리  ")

        # 도구 버튼
        toolbar = tk.Frame(tab, bg=self.BG)
        toolbar.pack(fill="x", padx=20, pady=(15, 10))
        ttk.Button(toolbar, text="✏️ 수정", style="Flat.TButton", command=self._edit_site).pack(side="left", padx=(0, 8))
        ttk.Button(toolbar, text="🔑 로그인 설정", style="Flat.TButton", command=self._edit_credentials).pack(side="left", padx=(0, 8))
        ttk.Button(toolbar, text="🔌 로그인 테스트", style="Flat.TButton", command=self._test_login).pack(side="left", padx=(0, 8))
        ttk.Button(toolbar, text="📤 계정 내보내기", style="Flat.TButton", command=self._export_accounts).pack(side="left", padx=(0, 8))
        ttk.Button(toolbar, text="📥 계정 가져오기", style="Flat.TButton", command=self._import_accounts).pack(side="left", padx=(0, 8))
        ttk.Button(toolbar, text="🗑️ 삭제", style="Danger.TButton", command=self._delete_site).pack(side="right")
        ttk.Button(toolbar, text="📥 데모 불러오기", style="Flat.TButton", command=self._load_demo).pack(side="right", padx=(0, 8))

        # 사이트 목록
        list_frame = tk.Frame(tab, bg=self.BG)
        list_frame.pack(fill="both", expand=True, padx=20, pady=(0, 15))

        cols = ("name", "url", "crawler", "login", "status")
        self.site_tree = ttk.Treeview(list_frame, columns=cols, show="headings", selectmode="browse")
        for col, txt, w in [("name", "사이트 이름", 150), ("url", "URL", 250), ("crawler", "크롤러", 80),
                            ("login", "로그인", 160), ("status", "상태", 80)]:
            self.site_tree.heading(col, text=txt)
            self.site_tree.column(col, width=w, minwidth=50)

        self._add_scrollbars(list_frame, self.site_tree)
        self.site_tree.bind("<Double-1>", lambda e: self._edit_site())

        self._refresh_site_list()

    # ──────── 메모장 탭 ────────
    def _build_memo_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  📝 메모장  ")

        # 상단 안내 + 저장 버튼
        header = tk.Frame(tab, bg=self.BG)
        header.pack(fill="x", padx=20, pady=(15, 5))

        tk.Label(header, text="사이트별 로그인 정보 등을 기록하세요",
                 bg=self.BG, fg=self.TEXT2, font=("맑은 고딕", 9)).pack(side="left")
        tk.Label(header, text="🔒 암호화 저장", bg=self.BG, fg=self.GREEN,
                 font=("맑은 고딕", 9, "bold")).pack(side="left", padx=(8, 0))

        ttk.Button(header, text="💾 저장", style="Green.TButton",
                   command=self._save_memo).pack(side="right")

        # 텍스트 영역
        text_frame = tk.Frame(tab, bg=self.BG)
        text_frame.pack(fill="both", expand=True, padx=20, pady=(5, 15))

        self.memo_text = tk.Text(
            text_frame, font=("맑은 고딕", 11), bg=self.ENTRY_BG, fg=self.TEXT,
            insertbackground=self.TEXT, relief="flat", wrap="word",
            padx=15, pady=12, spacing1=4, spacing3=4,
        )
        memo_scroll = ttk.Scrollbar(text_frame, orient="vertical", command=self.memo_text.yview)
        self.memo_text.configure(yscrollcommand=memo_scroll.set)
        self.memo_text.pack(side="left", fill="both", expand=True)
        memo_scroll.pack(side="right", fill="y")

        # 기존 메모 불러오기
        saved = self._load_memo()
        if saved:
            self.memo_text.insert("1.0", saved)
        else:
            # 기본 템플릿
            template = (
                "═══ 사이트별 로그인 정보 ═══\n\n"
                "▶ 바로팜\n"
                "  아이디: \n"
                "  비밀번호: \n\n"
                "▶ 유팜몰\n"
                "  아이디: \n"
                "  비밀번호: \n\n"
                "▶ 한미몰\n"
                "  아이디: \n"
                "  비밀번호: \n\n"
                "▶ 플랫팜\n"
                "  아이디: \n"
                "  비밀번호: \n\n"
                "▶ 새로팜\n"
                "  아이디: \n"
                "  비밀번호: \n\n"
                "═══ 기타 메모 ═══\n\n"
            )
            self.memo_text.insert("1.0", template)

    def _save_memo(self):
        """메모 내용을 암호화하여 파일에 저장"""
        content = self.memo_text.get("1.0", "end-1c")
        try:
            encrypted = cred_mgr.encrypt(content)
            MEMO_PATH.write_text(encrypted, encoding="utf-8")
            messagebox.showinfo("저장 완료", f"메모가 암호화되어 저장되었습니다.\n({cred_mgr.method})")
        except Exception as e:
            messagebox.showerror("저장 실패", f"메모 저장 중 오류: {e}")

    def _load_memo(self) -> str:
        """암호화된 메모 파일을 읽어서 복호화"""
        if not MEMO_PATH.exists():
            return ""
        try:
            encrypted = MEMO_PATH.read_text(encoding="utf-8")
            return cred_mgr.decrypt(encrypted)
        except Exception:
            return ""

    # ──────── 설정 탭 ────────
    def _build_settings_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text="  ⚙️ 설정  ")

        container = tk.Frame(tab, bg=self.BG)
        container.pack(padx=40, pady=30, anchor="nw")

        settings = self.config_data.get("settings", {})

        row = 0
        tk.Label(container, text="사이트당 최대 결과 수", bg=self.BG, fg=self.TEXT, font=("맑은 고딕", 10)).grid(row=row, column=0, sticky="w", pady=8)
        self.max_results_var = tk.StringVar(value=str(settings.get("max_results_per_site", 10)))
        tk.Entry(container, textvariable=self.max_results_var, width=8, bg=self.ENTRY_BG, fg=self.TEXT,
                 insertbackground=self.TEXT, relief="flat", font=("맑은 고딕", 11)).grid(row=row, column=1, sticky="w", padx=15)

        row += 1
        tk.Label(container, text="타임아웃 (초)", bg=self.BG, fg=self.TEXT, font=("맑은 고딕", 10)).grid(row=row, column=0, sticky="w", pady=8)
        self.timeout_var = tk.StringVar(value=str(settings.get("timeout_seconds", 30)))
        tk.Entry(container, textvariable=self.timeout_var, width=8, bg=self.ENTRY_BG, fg=self.TEXT,
                 insertbackground=self.TEXT, relief="flat", font=("맑은 고딕", 11)).grid(row=row, column=1, sticky="w", padx=15)

        row += 1
        tk.Label(container, text="", bg=self.BG).grid(row=row, column=0, pady=5)

        row += 1
        ttk.Button(container, text="💾 설정 저장", style="Green.TButton", command=self._save_settings).grid(row=row, column=0, sticky="w", pady=10)

        row += 2
        tk.Label(container, text="프로그램 정보", bg=self.BG, fg=self.TEXT, font=("맑은 고딕", 11, "bold")).grid(row=row, column=0, sticky="w", pady=(20, 5))
        row += 1
        info = f"버전: v{__version__}\n암호화: {cred_mgr.method}\n설정 파일: {CONFIG_PATH}"
        tk.Label(container, text=info, bg=self.BG, fg=self.TEXT2, font=("맑은 고딕", 9), justify="left").grid(row=row, column=0, columnspan=2, sticky="w")

    # ────────────────────────────────
    # 검색 로직
    # ────────────────────────────────
    def _do_search(self):
        query = self.search_var.get().strip()
        if not query:
            messagebox.showwarning("알림", "검색어를 입력하세요")
            return

        sites = [s for s in self.config_data.get("sites", []) if s.get("enabled", True)]
        if not sites:
            messagebox.showinfo("알림", "활성 사이트가 없습니다.\n'사이트 관리' 탭에서 사이트를 추가하세요.")
            return

        self.status_var.set(f"🔍 '{query}' 검색 중... ({len(sites)}개 사이트)")
        self.site_status_var.set("")
        self.tree.delete(*self.tree.get_children())
        for w in self.summary_frame.winfo_children():
            w.destroy()
        self.update_idletasks()

        def run():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                results = loop.run_until_complete(search_all(query, self.config_data))
            finally:
                loop.close()
            self.after(0, lambda: self._show_results(results, query))

        threading.Thread(target=run, daemon=True).start()

    def _show_results(self, results, query):
        self._all_products = []
        errors = []
        site_summary = []
        for r in results:
            if r.error:
                errors.append(f"{r.site_name}: {r.error}")
                site_summary.append(f"{r.site_name}:오류⚠")
            elif not r.products:
                site_summary.append(f"{r.site_name}:0건⚠")
            else:
                self._all_products.extend(r.products)
                note = f"(재검색: {r.fallback_query})" if r.fallback_query else ""
                site_summary.append(f"{r.site_name}:{len(r.products)}건{note}")
            self._site_img_cookies[r.site_name] = r.img_cookies
            self._site_img_sample[r.site_name] = r.img_sample
        self.site_status_var.set("사이트별 결과  " + "  ·  ".join(site_summary))
        self._img_diag_path = ""

        # 정렬
        sort_key = self.sort_var.get()
        if sort_key == "name":
            self._all_products.sort(key=lambda p: p.name)
        else:
            self._all_products.sort(key=lambda p: p.price if p.price > 0 else 999999999)

        self._last_query = query
        self._last_errors = errors
        self._render_products()

    # ──────── 이미지 없는 상품의 대체 이미지 (v10.0) ────────
    # 우선순위: 자기 이미지 → 약학정보원 → 드럭인포 → 다른 도매 사이트의 같은 상품 이미지
    def _own_imgs(self, p) -> list:
        """상품 자체 이미지 후보 (image_url, image_alts)"""
        return [u for u in [p.image_url, *p.image_alts] if (u or "").startswith("http")]

    def _own_ok(self, p) -> bool:
        """자체 이미지 후보 중 실패하지 않은 것이 있는지(받는 중 포함)"""
        return any(u not in self._thumb_fail for u in self._own_imgs(p))

    def _match_borrowed_images(self) -> dict:
        """이미지 주소가 없는 상품(서울약사신협 목록은 이미지 자체가 없음 — 사용자 진단
        파일)에 같은 상품명인 다른 상품의 이미지를 연결. 이름이 같으면 우선, 아니면 한
        쪽 이름이 다른 쪽에 포함되고 길이 비율 0.7 이상(예: "모드콜에스연질"↔
        "모드콜에스연질캡슐", "종근모드콜노즈시럽"↔"모드콜노즈시럽")인 것 중 가장 비슷한 것."""
        donors = []  # (키, 구분 표시, (URL, 사이트))
        for p in self._all_products:
            ok = [u for u in self._own_imgs(p) if u not in self._thumb_fail]
            k = product_name_key(p.name)
            if ok and len(k) >= 3:
                donors.append((k, product_variant_tags(p.name), (ok[0], p.site_name)))
        borrow = {}
        for idx, p in enumerate(self._all_products):
            if self._own_ok(p):
                continue
            k = product_name_key(p.name)
            if len(k) < 3:
                continue
            tags = product_variant_tags(p.name)
            # 이름 일치도 → 맛·용도 표시 일치(v10.1: "쏠라씨(블루베리)"엔 레몬보다 블루베리 이미지)
            best, best_rank = None, (0.0, 0)
            for dk, dtags, donor in donors:
                rank = (name_match_score(k, dk), len(tags & dtags))
                if rank[0] > 0 and rank > best_rank:
                    best, best_rank = donor, rank
            if best:
                borrow[idx] = best
        return borrow

    def _img_of(self, idx: int, p) -> tuple:
        """(표시할 이미지 URL, 대체 출처 또는 "") — 자기 이미지(대체 주소 포함) → 약학정보원/
        드럭인포 → 다른 사이트. v10.1: 앞 후보가 실패(403/404 등)하면 다음 후보로 넘어감
        (v10.0은 자기 이미지 주소가 있으면 실패해도 대체하지 않았음)."""
        cands = [(u, "") for u in self._own_imgs(p)]
        hit = self._img_finder.cached(product_name_key(p.name))
        if hit and hit[0]:
            cands.append(hit)
        if idx in self._img_borrow:
            cands.append(self._img_borrow[idx])
        for u, src in cands:
            if u not in self._thumb_fail:
                return u, src
        return cands[-1] if cands else ("", "")

    def _lookup_ext_images(self):
        """이미지 없는 상품의 이름으로 약학정보원·드럭인포를 백그라운드 검색(캐시에 없는 것만)"""
        keys = {}
        for idx, p in self._visible_products():
            if self._own_ok(p):
                continue
            k = product_name_key(p.name)
            if len(k) >= 3 and k not in self._ext_pending and self._img_finder.cached(k) is None:
                keys[k] = product_name_terms(p.name)
        if not keys:
            return
        self._ext_pending.update(keys)
        keys_set = set(keys)

        def run():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                loop.run_until_complete(self._img_finder.lookup_many(keys))
            except Exception:
                pass
            finally:
                loop.close()
            self.after(0, lambda: self._on_ext_images(keys_set))

        threading.Thread(target=run, daemon=True).start()

    def _on_ext_images(self, keys):
        self._ext_pending.difference_update(keys)
        self._refresh_row_images()

    def _refresh_row_images(self):
        """표의 각 행에 표시할 이미지 URL을 다시 정해 썸네일을 붙이고 안 받은 것은 받음.
        실패한 이미지가 생기면 다시 불려 다음 후보(대체 주소·약학정보원·다른 사이트)로 넘어감"""
        self._refresh_scheduled = False
        self._img_borrow = self._match_borrowed_images()
        self._thumb_rows = {}
        for idx, p in self._visible_products():
            iid = f"p_{idx}"
            img_url, _ = self._img_of(idx, p)
            photo = self._thumb_cache.get(img_url) if img_url.startswith("http") else None
            self.tree.item(iid, image=photo or "")
            if img_url.startswith("http"):
                self._thumb_rows.setdefault(img_url, []).append(iid)
        if self.show_images:
            self._lookup_ext_images()
            self._load_thumbnails()

    def _schedule_refresh(self):
        if not getattr(self, "_refresh_scheduled", False):
            self._refresh_scheduled = True
            self.after(50, self._refresh_row_images)

    def _on_toggle_soldout(self):
        """품절 제외 토글 → 설정 저장 후 현재 결과 다시 표시"""
        self.config_data.setdefault("settings", {})["hide_soldout"] = self.hide_soldout_var.get()
        save_config(self.config_data)
        if self._last_query:
            self._render_products()

    def _render_products(self):
        """_all_products를 요약 카드/테이블에 표시 (품절 제외 옵션 반영)"""
        hide_soldout = self.hide_soldout_var.get()
        # iid는 _all_products 인덱스를 유지해야 더블클릭/우클릭/즐겨찾기가 맞는 상품을 가리킴
        visible = [(i, p) for i, p in enumerate(self._all_products)
                   if not hide_soldout or p.in_stock]
        hidden_cnt = len(self._all_products) - len(visible)

        # 요약 카드
        for w in self.summary_frame.winfo_children():
            w.destroy()

        priced = [p for _, p in visible if p.price > 0]
        if visible:
            if priced:
                lowest = min(priced, key=lambda p: p.price)
                low_price = f"₩{lowest.price:,}"
                low_site = lowest.site_name
                low_name = lowest.name[:20]
            else:
                low_price = "-"
                low_site = "-"
                low_name = "-"
            cards_data = [
                ("총 검색 결과", f"{len(visible)}개", self.TEXT),
                ("최저가", low_price, self.GREEN),
                ("최저가 사이트", low_site, self.YELLOW),
                ("최저가 상품", low_name, self.TEXT),
            ]
            for title, value, color in cards_data:
                card = tk.Frame(self.summary_frame, bg=self.CARD_BG, padx=15, pady=8,
                                highlightthickness=1, highlightbackground=self.BORDER)
                card.pack(side="left", padx=(0, 10), fill="x", expand=True)
                tk.Label(card, text=title, bg=self.CARD_BG, fg=self.TEXT2, font=("맑은 고딕", 9)).pack(anchor="w")
                tk.Label(card, text=value, bg=self.CARD_BG, fg=color, font=("맑은 고딕", 13, "bold")).pack(anchor="w")

        # 테이블 채우기
        self.tree.delete(*self.tree.get_children())
        self._sort_col = None
        # 헤딩 화살표 초기화
        for c, (base_txt, _) in self._col_headings.items():
            self.tree.heading(c, text=base_txt)

        for idx, p in visible:
            name, spec, per_unit = split_name_spec(p)
            price_txt = f"₩{p.price:,}" if p.price > 0 else "가격문의"
            self.tree.insert("", "end", iid=f"p_{idx}",
                             values=(name, spec, price_txt, per_unit, p.site_name,
                                     "판매중" if p.in_stock else "품절"),
                             tags=() if p.in_stock else ("soldout",))
        self._refresh_row_images()

        # 상태 바
        hidden_txt = f" (품절 {hidden_cnt}개 숨김)" if hidden_cnt else ""
        self._status_base = f"✓ '{self._last_query}' 검색 완료 — {len(visible)}개 결과{hidden_txt}"
        self._update_status()

    def _update_status(self):
        err_txt = f"  |  ⚠ 오류: {', '.join(self._last_errors)}" if self._last_errors else ""
        self.status_var.set(f"{self._status_base}{self._pil_hint()}{self._img_status_txt()}{err_txt}")

    # ──────── 결과 이미지(썸네일) ────────
    def _pil_hint(self) -> str:
        if self.show_images and Image is None:
            return "  |  🖼 Pillow 미설치: PNG/GIF만 표시 (pip install pillow)"
        return ""

    def _apply_image_mode(self):
        """show_images 상태를 버튼 문구·표(썸네일 열/행 높이)에 반영"""
        self.img_btn.configure(text="🖼 이미지 숨기기" if self.show_images else "🖼 이미지 보기")
        ttk.Style(self).configure("Results.Treeview",
                                  rowheight=self.ROW_H_WITH_IMG if self.show_images else self.ROW_H)
        self.tree.configure(show="tree headings" if self.show_images else "headings")
        self._reset_tree_columns()

    def _reset_tree_columns(self):
        """결과 표 열 너비를 기본값으로 되돌리고 남는 폭은 상품명 열에 줌 (v11.0).
        Tk는 창이 넓을 때 늘려 둔 열을, 이미지 열(#0)이 새로 생겨도 다시 줄이지 않아
        (창 크기를 바꿔도 그대로 — 실측) 이미지를 켜면 오른쪽 열이 밀려 잘렸음."""
        self.update_idletasks()
        avail = self.tree.winfo_width() - (self.tree.column("#0", "width") if self.show_images else 0)
        base = sum(w for _, w in self._col_headings.values())
        for col, (_, w) in self._col_headings.items():
            extra = max(0, avail - base - 4) if col == "name" and avail > 1 else 0
            self.tree.column(col, width=w + extra)

    def _on_toggle_images(self):
        """이미지 보이기/숨기기 토글 → 설정 저장 후 즉시 반영"""
        self.show_images = not self.show_images
        self.config_data.setdefault("settings", {})["show_images"] = self.show_images
        save_config(self.config_data)
        self._apply_image_mode()
        if self._last_query:
            self._render_products()

    def _visible_products(self):
        """현재 표에 보이는 (인덱스, 상품) 목록"""
        return [(int(iid[2:]), self._all_products[int(iid[2:])]) for iid in self.tree.get_children("")
                if iid.startswith("p_") and int(iid[2:]) < len(self._all_products)]

    def _img_status_txt(self) -> str:
        """이미지가 안 보이는 사이트를 사유와 함께 요약 (예: 팜스트리트 5/5 HTTP 302)"""
        if not self.show_images or not self._last_query:
            return ""
        stats = {}
        for idx, p in self._visible_products():
            st = stats.setdefault(p.site_name, {"n": 0, "bad": 0, "why": {}})
            st["n"] += 1
            url, _ = self._img_of(idx, p)
            if not url.startswith("http"):
                why = "주소 없음"
                if product_name_key(p.name) in self._ext_pending:
                    continue
            elif url in self._thumb_fail:
                why = self._thumb_fail[url]
            else:
                continue
            st["bad"] += 1
            st["why"][why] = st["why"].get(why, 0) + 1
        parts = [f"{site} {st['bad']}/{st['n']}({max(st['why'], key=st['why'].get)})"
                 for site, st in stats.items() if st["bad"]]
        if not parts:
            return ""
        diag = f" — 진단: {self._img_diag_path}" if self._img_diag_path else ""
        return "  |  🖼 이미지 안 보임: " + " · ".join(parts) + diag

    def _write_img_diag(self):
        """이미지가 안 보이는 사이트의 주소·실패 사유·상품 원본 샘플을 debug/에 저장.
        로그인 후에만 보이는 목록 구조를 확인해 사이트별로 고치기 위한 자료 (v9.0)"""
        by_site = {}
        for idx, p in self._visible_products():
            url, src = self._img_of(idx, p)
            why = ("주소 없음(약학정보원·드럭인포에도 없음)" if not url.startswith("http")
                   else self._thumb_fail.get(url))
            if why:
                if src:
                    why = f"{src} 대체 이미지: {why}"
                by_site.setdefault(p.site_name, []).append((p.name, url, why))
        if not by_site:
            return
        lines = [f"이미지 진단 — 검색어 '{self._last_query}' / v{__version__} / {datetime.now():%Y-%m-%d %H:%M:%S}",
                 f"Pillow: {'있음' if Image is not None else '없음'}", ""]
        for site, rows in by_site.items():
            lines.append(f"■ {site} — 안 보임 {len(rows)}건")
            for name, url, why in rows[:20]:
                lines.append(f"  - [{why}] {name[:40]}  {url or '(없음)'}")
            cookie_names = sorted({m.key for m in self._site_img_cookies.get(site, [])})
            lines.append(f"  검색 세션 쿠키 이름(값 생략): {', '.join(cookie_names) or '없음'}")
            lines.append("  첫 상품 원본(목록 HTML/JSON):")
            lines.append("  " + (self._site_img_sample.get(site) or "(없음)").replace("\n", "\n  "))
            lines.append("")
        try:
            DEBUG_DIR.mkdir(exist_ok=True)
            path = DEBUG_DIR / f"이미지진단_{datetime.now():%Y%m%d_%H%M%S}.txt"
            path.write_text("\n".join(lines), encoding="utf-8")
            self._img_diag_path = f"debug/{path.name}"
        except Exception:
            self._img_diag_path = "(저장 실패)"

    def _load_thumbnails(self):
        """현재 표에 있는 상품 중 아직 안 받은 이미지를 백그라운드로 받아 옴.
        v9.0: 사이트별로 검색 때의 로그인 쿠키를 같이 보내고, 실패 사유를 기록."""
        todo = [u for u in self._thumb_rows
                if u not in self._thumb_cache and u not in self._thumb_pending]
        if not todo:
            self.after(0, self._on_thumb_batch_done)
            return
        self._thumb_pending.update(todo)
        todo_set = set(todo)
        referers, site_of = {}, {}
        for p in self._all_products:
            for u in self._own_imgs(p):
                if u in todo_set:
                    site_of.setdefault(u, p.site_name)
                    if p.url.startswith("http"):
                        referers.setdefault(u, p.url)
        by_site = {}
        for u in todo:
            by_site.setdefault(site_of.get(u, ""), []).append(u)
        cookies = {site: list(self._site_img_cookies.get(site, [])) for site in by_site}

        async def fetch_site(site, urls, sem):
            headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                                     "Chrome/125.0.0.0 Safari/537.36",
                       "Accept": "image/avif,image/webp,image/png,image/*,*/*;q=0.8"}
            jar = _make_cookie_jar()
            for m in cookies.get(site, []):
                host = (m["domain"] or "").lstrip(".")
                if host:
                    try:
                        jar.update_cookies({m.key: m}, response_url=YarlURL(f"https://{host}/"))
                    except Exception:
                        pass
            timeout = aiohttp.ClientTimeout(total=10)
            async with aiohttp.ClientSession(headers=headers, timeout=timeout, cookie_jar=jar) as session:
                async def fetch(url):
                    data, why = None, ""
                    async with sem:
                        try:
                            ref = referers.get(url)
                            async with session.get(url, headers={"Referer": ref} if ref else None) as resp:
                                ctype = resp.headers.get("Content-Type", "").split(";")[0]
                                if resp.status != 200:
                                    why = f"HTTP {resp.status}"
                                elif ctype.startswith("text/"):
                                    why = f"이미지 아님({ctype})"
                                else:
                                    # v10.0: content.read(n)은 '지금 도착한 만큼'(약 16KB)만 돌려줌 —
                                    # v9.0은 이것만 받아 큰 이미지가 전부 "해석 실패"였음(사용자
                                    # 진단 파일 + 실측: 16KB → truncated, 전체 → 정상). 끝까지 받음.
                                    buf = bytearray()
                                    async for chunk in resp.content.iter_chunked(64 * 1024):
                                        buf += chunk
                                        if len(buf) > self.MAX_IMG_BYTES:
                                            break
                                    if len(buf) > self.MAX_IMG_BYTES:
                                        why = "파일이 너무 큼"
                                    else:
                                        data = bytes(buf)
                        except asyncio.TimeoutError:
                            why = "시간 초과"
                        except Exception as e:
                            why = f"연결 실패({type(e).__name__})"
                    thumb = self._decode_thumb(data) if data else None
                    if data and thumb is None:
                        why = "형식 미지원(Pillow 없음)" if Image is None else "이미지 해석 실패"
                    self.after(0, lambda: self._on_thumb_loaded(url, thumb, why))
                await asyncio.gather(*(fetch(u) for u in urls))

        async def fetch_all():
            sem = asyncio.Semaphore(8)
            await asyncio.gather(*(fetch_site(site, urls, sem) for site, urls in by_site.items()))

        def run():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                loop.run_until_complete(fetch_all())
            finally:
                loop.close()

        threading.Thread(target=run, daemon=True).start()

    def _on_thumb_batch_done(self):
        """(메인 스레드) 받을 이미지가 다 끝나면 진단 파일 저장·상태줄 갱신"""
        if (self._thumb_pending or self._ext_pending or not self._last_query
                or getattr(self, "_refresh_scheduled", False)):
            return
        if not self._img_diag_path and self._img_status_txt():
            self._write_img_diag()
        self._update_status()

    def _decode_thumb(self, data: bytes):
        """이미지 바이트 → 정사각 썸네일. Pillow면 PIL Image, 아니면 원본 바이트(PNG/GIF만 가능)"""
        if Image is None:
            return data
        try:
            img = Image.open(io.BytesIO(data))
            img.thumbnail((self.THUMB_SIZE, self.THUMB_SIZE))
            img = img.convert("RGBA")
            canvas = Image.new("RGBA", (self.THUMB_SIZE, self.THUMB_SIZE), (255, 255, 255, 0))
            canvas.paste(img, ((self.THUMB_SIZE - img.width) // 2, (self.THUMB_SIZE - img.height) // 2), img)
            return canvas
        except Exception:
            return None

    def _on_thumb_loaded(self, url: str, thumb, why: str = ""):
        """(메인 스레드) 받은 썸네일을 PhotoImage로 만들어 캐시·표에 반영"""
        self._thumb_pending.discard(url)
        photo = None
        try:
            if thumb is None:
                pass
            elif Image is not None:
                photo = ImageTk.PhotoImage(thumb)
            else:
                photo = tk.PhotoImage(data=base64.b64encode(thumb).decode())
                factor = max(1, -(-max(photo.width(), photo.height()) // self.THUMB_SIZE))
                if factor > 1:
                    photo = photo.subsample(factor)
        except Exception:
            photo = None
        self._thumb_cache[url] = photo
        if photo:
            self._thumb_fail.pop(url, None)
            for iid in self._thumb_rows.get(url, []):
                if self.tree.exists(iid):
                    self.tree.item(iid, image=photo)
        else:
            self._thumb_fail[url] = why or "이미지 해석 실패"
            self._schedule_refresh()
        if not self._thumb_pending:
            self._on_thumb_batch_done()

    def _sort_tree(self, col):
        """컬럼 클릭 → 오름차순/내림차순 토글 정렬"""
        if self._sort_col == col:
            self._sort_asc = not self._sort_asc
        else:
            self._sort_col = col
            self._sort_asc = True

        items = [(self.tree.set(k, col), k) for k in self.tree.get_children("")]

        if col == "price":
            def num_key(t):
                digits = re.sub(r"[^\d]", "", t[0])
                v = int(digits) if digits else (999999999 if self._sort_asc else -1)
                return v
            items.sort(key=num_key, reverse=not self._sort_asc)
        elif col == "per_unit":
            # 단위가 같은 것끼리 모아 싼 순서로. 단위당 가격을 모르는 상품은 항상 맨 뒤
            known = [t for t in items if t[0] != "-"]
            known.sort(key=lambda t: float(re.sub(r"[^\d.]", "", t[0].split("/")[0])), reverse=not self._sort_asc)
            known.sort(key=lambda t: t[0].split("/")[1])
            items = known + [t for t in items if t[0] == "-"]
        elif col == "spec":
            items.sort(key=lambda t: _natural_key(t[0]), reverse=not self._sort_asc)
        else:
            items.sort(key=lambda t: t[0].lower(), reverse=not self._sort_asc)

        for idx, (_, k) in enumerate(items):
            self.tree.move(k, "", idx)

        # 헤딩에 ▲/▼ 표시
        arrow = " ▲" if self._sort_asc else " ▼"
        for c, (base_txt, _) in self._col_headings.items():
            display = base_txt + arrow if c == col else base_txt
            self.tree.heading(c, text=display)

    def _on_tree_double_click(self, event):
        sel = self.tree.selection()
        if not sel:
            return
        iid = sel[0]
        if iid.startswith("p_"):
            idx = int(iid[2:])
            if 0 <= idx < len(self._all_products):
                self._open_product_search_by_idx(idx)

    def _open_product_search_by_idx(self, idx: int):
        """상품명으로 해당 사이트 검색 결과 페이지 열기"""
        p = self._all_products[idx]
        pattern = SITE_SEARCH_PATTERNS.get(p.site_name, "")
        if pattern:
            url = pattern.replace("{query}", quote(p.name))
        else:
            url = p.url
        if url.startswith("http"):
            webbrowser.open(url)

    def _get_selected_product_idx(self) -> int:
        """현재 선택된 트리 행의 _all_products 인덱스 반환"""
        sel = self.tree.selection()
        if not sel:
            return -1
        iid = sel[0]
        if iid.startswith("p_"):
            return int(iid[2:])
        return -1

    def _on_tree_right_click(self, event):
        """우클릭 컨텍스트 메뉴"""
        row_id = self.tree.identify_row(event.y)
        col_id = self.tree.identify_column(event.x)
        if not row_id or not col_id:
            return
        self.tree.selection_set(row_id)

        # 클릭된 셀 값 추출
        cols = self.tree["columns"]
        try:
            col_idx = int(col_id.replace("#", "")) - 1
        except ValueError:
            col_idx = -1
        cell_val = self.tree.set(row_id, cols[col_idx]) if 0 <= col_idx < len(cols) else ""
        self._ctx_last_cell = cell_val
        self._ctx_last_row  = row_id

        # 메뉴 레이블 업데이트
        preview = cell_val[:28] + "…" if len(cell_val) > 28 else cell_val
        self._ctx_menu.entryconfig(0, label=f"📋  복사:  {preview}")
        self._ctx_menu.post(event.x_root, event.y_root)

    def _copy_cell(self):
        """클립보드에 셀 값 복사"""
        val = getattr(self, "_ctx_last_cell", "")
        self.clipboard_clear()
        self.clipboard_append(val)

    def _open_product_search(self):
        """우클릭 메뉴에서 사이트 검색 열기"""
        idx = self._get_selected_product_idx()
        if idx >= 0:
            self._open_product_search_by_idx(idx)

    def _add_to_favorites(self):
        """선택된 상품을 즐겨찾기에 추가"""
        idx = self._get_selected_product_idx()
        if idx < 0:
            return
        p = self._all_products[idx]
        favs = self.config_data.setdefault("favorites", [])
        # 중복 확인 (같은 사이트 + 이름)
        for f in favs:
            if f["site_name"] == p.site_name and f["name"] == p.name:
                messagebox.showinfo("알림", f"'{p.name[:30]}'\n이미 즐겨찾기에 있습니다.")
                return
        favs.append({
            "site_name": p.site_name,
            "name": p.name,
            "price": p.price,
            "unit_price": p.unit_price or "",
            "maker": p.extra_info.get("제조사", ""),
            "url": p.url,
            "added_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
        })
        save_config(self.config_data)
        self._refresh_favorites()
        self.status_var.set(f"⭐ '{p.name[:25]}' 즐겨찾기 추가됨")

    # ────────────────────────────────
    # 사이트 관리
    # ────────────────────────────────
    def _refresh_site_list(self):
        self.site_tree.delete(*self.site_tree.get_children())
        for s in self.config_data.get("sites", []):
            username = s.get("credentials", {}).get("username", "")
            if s.get("requires_login"):
                login_info = f"🔒 {username}" if username else "🔑 미설정"
            else:
                login_info = "🔓 불필요"
            status = "✓ 활성" if s.get("enabled", True) else "✗ 비활성"
            builtin = "📌 " if s.get("builtin") else ""
            self.site_tree.insert("", "end", values=(
                builtin + s.get("name", ""), s.get("base_url", ""),
                s.get("crawler_type", "generic"), login_info, status
            ))

    def _get_selected_site_idx(self):
        sel = self.site_tree.selection()
        if not sel:
            messagebox.showinfo("알림", "사이트를 선택하세요")
            return None
        return self.site_tree.index(sel[0])

    def _edit_site(self):
        idx = self._get_selected_site_idx()
        if idx is not None:
            SiteDialog(self, "사이트 수정", idx)

    def _edit_credentials(self):
        idx = self._get_selected_site_idx()
        if idx is None:
            return
        CredentialDialog(self, idx)

    def _delete_site(self):
        idx = self._get_selected_site_idx()
        if idx is None:
            return
        name = self.config_data["sites"][idx]["name"]
        if messagebox.askyesno("삭제 확인", f"'{name}' 사이트를 삭제하시겠습니까?"):
            self.config_data["sites"].pop(idx)
            save_config(self.config_data)
            self._refresh_site_list()

    def _test_login(self):
        """모든 사이트 로그인을 순차 테스트하고 결과를 하나의 팝업에 표시"""
        sites = self.config_data.get("sites", [])
        login_sites = [s for s in sites if s.get("credentials", {}).get("username")]

        if not login_sites:
            messagebox.showinfo("알림", "로그인 정보가 설정된 사이트가 없습니다.\n'🔑 로그인 설정'으로 먼저 설정하세요.")
            return

        self.status_var.set(f"🔐 로그인 테스트 중... ({len(login_sites)}개 사이트)")
        self.update_idletasks()

        def run():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            results = []

            for site in login_sites:
                name = site.get("name", "")
                try:
                    crawler = create_crawler(site)
                    try:
                        loop.run_until_complete(crawler.login())
                        if crawler.logged_in:
                            results.append(f"✅ {name}: 로그인 성공")
                        else:
                            results.append(f"❌ {name}: 로그인 실패{login_failure_hint(site)}")
                    finally:
                        loop.run_until_complete(crawler.close())
                except Exception as ex:
                    err_msg = str(ex)
                    results.append(f"❌ {name}: {err_msg}{login_failure_hint(site)}")

            loop.close()
            msg = "\n".join(results)
            self.after(0, lambda m=msg: self._show_login_results(m, len(login_sites)))

        threading.Thread(target=run, daemon=True).start()

    def _show_login_results(self, msg, count):
        """로그인 테스트 결과 팝업"""
        success = msg.count("✅")
        self.status_var.set(f"🔐 로그인 테스트 완료 — {success}/{count} 성공")
        title = f"로그인 테스트 결과 ({success}/{count})"
        if success == count:
            messagebox.showinfo(title, msg)
        else:
            messagebox.showwarning(title, msg)

    # ──────── 계정 내보내기/가져오기 (v12.0) ────────
    def _export_accounts(self):
        from tkinter import filedialog
        accounts = collect_export_accounts(self.config_data)
        if not accounts:
            messagebox.showinfo("알림", "내보낼 계정이 없습니다.\n'🔑 로그인 설정'으로 먼저 계정을 저장하세요.")
            return
        unreadable = [a["name"] for a in accounts if not a["password"]]
        if unreadable and not messagebox.askyesno(
                "확인", "다음 사이트는 저장된 비밀번호를 읽을 수 없어 아이디만 내보냅니다:\n"
                + ", ".join(unreadable) + "\n\n계속할까요?"):
            return
        dlg = TransferPasswordDialog(self, "📤 계정 내보내기",
                                     f"계정 {len(accounts)}개를 암호화해 파일로 저장합니다.\n"
                                     "다른 PC에서 가져올 때 이 암호가 필요합니다.", confirm=True)
        pw = dlg.result
        if not pw:
            return
        path = filedialog.asksaveasfilename(
            parent=self, title="계정 파일 저장", defaultextension=CRED_EXPORT_EXT,
            initialfile=f"도매계정_{datetime.now():%Y%m%d}{CRED_EXPORT_EXT}",
            filetypes=[("계정 파일", "*" + CRED_EXPORT_EXT), ("모든 파일", "*.*")])
        if not path:
            return
        try:
            self.config(cursor="watch"); self.update_idletasks()
            blob = encrypt_accounts(accounts, pw)
            Path(path).write_bytes(blob)
        except CredentialTransferError as ex:
            messagebox.showerror("내보내기 실패", str(ex)); return
        except Exception as ex:
            messagebox.showerror("내보내기 실패", f"{type(ex).__name__}: {ex}"); return
        finally:
            self.config(cursor="")
        messagebox.showinfo("내보내기 완료",
                            f"계정 {len(accounts)}개를 저장했습니다.\n{path}\n\n"
                            "다른 PC에서 '📥 계정 가져오기'로 이 파일과 암호를 입력하세요.\n"
                            "암호를 잊으면 파일을 열 수 없습니다.")

    def _import_accounts(self):
        from tkinter import filedialog
        path = filedialog.askopenfilename(
            parent=self, title="계정 파일 열기",
            filetypes=[("계정 파일", "*" + CRED_EXPORT_EXT), ("모든 파일", "*.*")])
        if not path:
            return
        try:
            blob = Path(path).read_bytes()
        except Exception as ex:
            messagebox.showerror("가져오기 실패", f"파일을 읽을 수 없습니다: {ex}"); return
        while True:
            pw = TransferPasswordDialog(self, "📥 계정 가져오기",
                                        "내보낼 때 설정한 암호를 입력하세요.").result
            if not pw:
                return
            try:
                self.config(cursor="watch"); self.update_idletasks()
                data = decrypt_accounts(blob, pw)
                break
            except CredentialTransferError as ex:
                if "암호가 틀렸" in str(ex):
                    if messagebox.askretrycancel("가져오기 실패", str(ex)):
                        continue
                    return
                messagebox.showerror("가져오기 실패", str(ex)); return
            finally:
                self.config(cursor="")

        plan = plan_import(self.config_data, data["accounts"])
        overwrite = False
        if plan["conflict"]:
            lines = [f"• {s.get('name')}: {s.get('credentials', {}).get('username', '')} → {a['username']}"
                     for s, a in plan["conflict"]]
            ans = messagebox.askyesnocancel(
                "기존 계정과 다름",
                "다음 사이트는 이 PC에 이미 다른 계정(또는 비밀번호)이 저장돼 있습니다:\n"
                + "\n".join(lines) + "\n\n예: 가져온 계정으로 덮어쓰기\n"
                "아니오: 이 사이트들은 기존 계정 유지\n취소: 가져오기 중단")
            if ans is None:
                return
            overwrite = ans
        count = apply_import(self.config_data, plan, overwrite)
        if count:
            save_config(self.config_data)
            self._refresh_site_list()
        msg = [f"반영: {count}개"]
        if plan["same"]:
            msg.append(f"이미 같음: {len(plan['same'])}개")
        if plan["conflict"] and not overwrite:
            msg.append(f"기존 유지: {len(plan['conflict'])}개")
        if plan["add_site"]:
            msg.append("새로 추가한 사이트: " + ", ".join(a["name"] for _, a in plan["add_site"]))
        if plan["missing"]:
            msg.append("이 PC에 없는 사이트(건너뜀): " + ", ".join(a["name"] for _, a in plan["missing"]))
        no_pw = [a["name"] for _, a in plan["new"] + plan["add_site"] + (plan["conflict"] if overwrite else [])
                 if not a.get("password")]
        if no_pw:
            msg.append("비밀번호 없이 아이디만 가져옴: " + ", ".join(no_pw))
        messagebox.showinfo("가져오기 완료", "\n".join(msg) + f"\n\n(원본 내보내기: {data.get('exported_at', '?')})")

    def _load_demo(self):
        import copy
        if self.config_data.get("sites") and not messagebox.askyesno("확인", "사용자 추가 사이트를 제거하고 데모를 불러올까요?\n(내장 사이트는 유지됩니다)"):
            return
        # 내장 사이트 유지 + 데모 추가
        builtin = [copy.deepcopy(s) for s in BUILTIN_SITES]
        demos = [
            {"name": "데모도매A", "enabled": True, "crawler_type": "demo",
             "base_url": "https://demo-a.example.com", "requires_login": True,
             "credentials": {"username": "demo", "password_encrypted": cred_mgr.encrypt("demo")},
             "login_config": SITE_TEMPLATE["login_config"].copy(), "selectors": {}, "extra_config": {}},
            {"name": "데모도매B", "enabled": True, "crawler_type": "demo",
             "base_url": "https://demo-b.example.com", "requires_login": True,
             "credentials": {"username": "demo", "password_encrypted": cred_mgr.encrypt("demo")},
             "login_config": SITE_TEMPLATE["login_config"].copy(), "selectors": {}, "extra_config": {}},
        ]
        # 기존 내장 사이트의 로그인 정보 보존
        # (builtin_id로 매칭 — crawler_type만 쓰면 "generic"을 공유하는
        #  여러 내장 사이트가 서로 다른 사이트의 로그인 정보를 잘못 물려받음)
        for bs in builtin:
            for existing in self.config_data.get("sites", []):
                if existing.get("builtin_id") == bs["builtin_id"]:
                    bs["credentials"] = existing.get("credentials", bs["credentials"])
                    break
        self.config_data["sites"] = builtin + demos
        save_config(self.config_data)
        self._refresh_site_list()
        messagebox.showinfo("완료", "데모 사이트 2개가 추가되었습니다.\n내장 사이트의 로그인 정보는 유지됩니다.")

    def _save_settings(self):
        try:
            mx = int(self.max_results_var.get())
            to = int(self.timeout_var.get())
        except ValueError:
            messagebox.showerror("오류", "숫자를 입력하세요")
            return
        self.config_data.setdefault("settings", {})["max_results_per_site"] = mx
        self.config_data["settings"]["timeout_seconds"] = to
        save_config(self.config_data)
        messagebox.showinfo("저장", "설정이 저장되었습니다.")


# ═══════════════════════════════════════════════════════════════
# 6. 다이얼로그 — 사이트 추가/수정
# ═══════════════════════════════════════════════════════════════

class SiteDialog(tk.Toplevel):
    def __init__(self, parent: App, title: str, edit_idx=None):
        super().__init__(parent)
        self.parent = parent
        self.edit_idx = edit_idx
        self.title(title)
        self.geometry("560x620")
        self.configure(bg=App.BG)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        existing = parent.config_data["sites"][edit_idx] if edit_idx is not None else None

        container = tk.Frame(self, bg=App.BG, padx=25, pady=20)
        container.pack(fill="both", expand=True)

        row = 0
        def add_field(label, default=""):
            nonlocal row
            tk.Label(container, text=label, bg=App.BG, fg=App.TEXT, font=("맑은 고딕", 10)).grid(row=row, column=0, sticky="w", pady=6)
            var = tk.StringVar(value=default)
            tk.Entry(container, textvariable=var, width=40, bg=App.ENTRY_BG, fg=App.TEXT,
                     insertbackground=App.TEXT, relief="flat", font=("맑은 고딕", 10)).grid(row=row, column=1, sticky="ew", padx=(10, 0), pady=6, ipady=4)
            row += 1
            return var

        self.name_var = add_field("사이트 이름", existing["name"] if existing else "")
        self.url_var = add_field("사이트 URL", existing.get("base_url", "") if existing else "https://")

        # 크롤러 유형
        tk.Label(container, text="크롤러 유형", bg=App.BG, fg=App.TEXT, font=("맑은 고딕", 10)).grid(row=row, column=0, sticky="w", pady=6)
        self.crawler_var = tk.StringVar(value=existing.get("crawler_type", "generic") if existing else "generic")
        crawler_combo = ttk.Combobox(container, textvariable=self.crawler_var, values=["generic", "demo"] + list(CUSTOM_CRAWLERS.keys()),
                                     state="readonly", width=15)
        crawler_combo.grid(row=row, column=1, sticky="w", padx=(10, 0), pady=6)
        row += 1

        # 로그인 필요 여부
        self.login_var = tk.BooleanVar(value=existing.get("requires_login", False) if existing else False)
        tk.Checkbutton(container, text="로그인 필요", variable=self.login_var, bg=App.BG, fg=App.TEXT,
                       selectcolor=App.BG3, activebackground=App.BG, activeforeground=App.TEXT,
                       font=("맑은 고딕", 10), command=self._toggle_login).grid(row=row, column=0, columnspan=2, sticky="w", pady=6)
        row += 1

        # 로그인 정보
        self.login_frame = tk.LabelFrame(container, text="  로그인 정보  ", bg=App.BG, fg=App.TEXT2,
                                          font=("맑은 고딕", 9, "bold"), padx=15, pady=10)
        self.login_frame.grid(row=row, column=0, columnspan=2, sticky="ew", pady=8)
        row += 1

        lr = 0
        ec = existing.get("credentials", {}) if existing else {}
        el = existing.get("login_config", {}) if existing else {}

        tk.Label(self.login_frame, text="아이디", bg=App.BG, fg=App.TEXT, font=("맑은 고딕", 9)).grid(row=lr, column=0, sticky="w", pady=4)
        self.user_var = tk.StringVar(value=ec.get("username", ""))
        tk.Entry(self.login_frame, textvariable=self.user_var, width=25, bg=App.ENTRY_BG, fg=App.TEXT,
                 insertbackground=App.TEXT, relief="flat", font=("맑은 고딕", 10)).grid(row=lr, column=1, sticky="w", padx=10, ipady=3)
        lr += 1

        tk.Label(self.login_frame, text="비밀번호", bg=App.BG, fg=App.TEXT, font=("맑은 고딕", 9)).grid(row=lr, column=0, sticky="w", pady=4)
        self.pw_var = tk.StringVar()
        tk.Entry(self.login_frame, textvariable=self.pw_var, show="●", width=25, bg=App.ENTRY_BG, fg=App.TEXT,
                 insertbackground=App.TEXT, relief="flat", font=("맑은 고딕", 10)).grid(row=lr, column=1, sticky="w", padx=10, ipady=3)
        if existing and ec.get("password_encrypted"):
            self.pw_var.set("••••••••")  # 플레이스홀더
        lr += 1

        tk.Label(self.login_frame, text="로그인 URL", bg=App.BG, fg=App.TEXT, font=("맑은 고딕", 9)).grid(row=lr, column=0, sticky="w", pady=4)
        self.login_url_var = tk.StringVar(value=el.get("login_url", "/member/login"))
        tk.Entry(self.login_frame, textvariable=self.login_url_var, width=25, bg=App.ENTRY_BG, fg=App.TEXT,
                 insertbackground=App.TEXT, relief="flat", font=("맑은 고딕", 10)).grid(row=lr, column=1, sticky="w", padx=10, ipady=3)
        lr += 1

        tk.Label(self.login_frame, text="ID 필드명", bg=App.BG, fg=App.TEXT, font=("맑은 고딕", 9)).grid(row=lr, column=0, sticky="w", pady=4)
        lf = el.get("login_fields", {})
        id_field_name = list(lf.keys())[0] if lf else "user_id"
        self.id_field_var = tk.StringVar(value=id_field_name)
        tk.Entry(self.login_frame, textvariable=self.id_field_var, width=15, bg=App.ENTRY_BG, fg=App.TEXT,
                 insertbackground=App.TEXT, relief="flat", font=("맑은 고딕", 10)).grid(row=lr, column=1, sticky="w", padx=10, ipady=3)
        lr += 1

        tk.Label(self.login_frame, text="PW 필드명", bg=App.BG, fg=App.TEXT, font=("맑은 고딕", 9)).grid(row=lr, column=0, sticky="w", pady=4)
        pw_field_name = list(lf.keys())[1] if len(lf) > 1 else "password"
        self.pw_field_var = tk.StringVar(value=pw_field_name)
        tk.Entry(self.login_frame, textvariable=self.pw_field_var, width=15, bg=App.ENTRY_BG, fg=App.TEXT,
                 insertbackground=App.TEXT, relief="flat", font=("맑은 고딕", 10)).grid(row=lr, column=1, sticky="w", padx=10, ipady=3)
        lr += 1

        self._toggle_login()

        # 검색 셀렉터 (간략)
        sel_frame = tk.LabelFrame(container, text="  검색 CSS 셀렉터 (Generic 크롤러)  ", bg=App.BG, fg=App.TEXT2,
                                   font=("맑은 고딕", 9, "bold"), padx=15, pady=10)
        sel_frame.grid(row=row, column=0, columnspan=2, sticky="ew", pady=8)
        row += 1

        es = existing.get("selectors", {}) if existing else {}
        self.sel_vars = {}
        for sr, (key, default) in enumerate([
            ("search_url_pattern", "/search?q={query}"),
            ("product_list", ".product-item"),
            ("product_name", ".product-name"),
            ("product_price", ".product-price"),
        ]):
            tk.Label(sel_frame, text=key, bg=App.BG, fg=App.TEXT2, font=("맑은 고딕", 8)).grid(row=sr, column=0, sticky="w", pady=2)
            v = tk.StringVar(value=es.get(key, default))
            tk.Entry(sel_frame, textvariable=v, width=30, bg=App.ENTRY_BG, fg=App.TEXT,
                     insertbackground=App.TEXT, relief="flat", font=("맑은 고딕", 9)).grid(row=sr, column=1, sticky="w", padx=10, ipady=2)
            self.sel_vars[key] = v

        # 버튼
        btn_frame = tk.Frame(container, bg=App.BG)
        btn_frame.grid(row=row, column=0, columnspan=2, pady=(15, 0))
        ttk.Button(btn_frame, text="💾 저장", style="Green.TButton", command=self._save).pack(side="left", padx=(0, 10))
        ttk.Button(btn_frame, text="취소", style="Flat.TButton", command=self.destroy).pack(side="left")

        container.columnconfigure(1, weight=1)

    def _toggle_login(self):
        state = "normal" if self.login_var.get() else "disabled"
        for child in self.login_frame.winfo_children():
            try:
                child.configure(state=state)
            except:
                pass

    def _save(self):
        name = self.name_var.get().strip()
        url = self.url_var.get().strip()
        if not name or not url:
            messagebox.showwarning("알림", "사이트 이름과 URL은 필수입니다", parent=self)
            return

        site = json.loads(json.dumps(SITE_TEMPLATE))
        site["name"] = name
        site["base_url"] = url
        site["crawler_type"] = self.crawler_var.get()
        site["requires_login"] = self.login_var.get()

        if self.login_var.get():
            site["credentials"]["username"] = self.user_var.get().strip()
            pw = self.pw_var.get().strip()
            if pw and pw != "••••••••":
                pw = confirm_password_input(pw, self)
                if pw is None:
                    return
                site["credentials"]["password_encrypted"] = cred_mgr.encrypt(pw)
            elif self.edit_idx is not None:
                # 비밀번호 미변경 → 기존 유지
                old = self.parent.config_data["sites"][self.edit_idx]
                site["credentials"]["password_encrypted"] = old.get("credentials", {}).get("password_encrypted", "")

            site["login_config"]["login_url"] = self.login_url_var.get()
            site["login_config"]["login_fields"] = {
                self.id_field_var.get(): "{username}",
                self.pw_field_var.get(): "{password}",
            }

        for key, var in self.sel_vars.items():
            site["selectors"][key] = var.get()

        if self.edit_idx is not None:
            # 수정 — 기존의 enabled 상태 및 builtin 표시 유지
            old_site = self.parent.config_data["sites"][self.edit_idx]
            site["enabled"] = old_site.get("enabled", True)
            if old_site.get("builtin"):
                site["builtin"] = True
                if old_site.get("builtin_id"):
                    site["builtin_id"] = old_site["builtin_id"]
            self.parent.config_data["sites"][self.edit_idx] = site
        else:
            self.parent.config_data.setdefault("sites", []).append(site)

        save_config(self.parent.config_data)
        self.parent._refresh_site_list()
        self.destroy()


# ═══════════════════════════════════════════════════════════════
# 7. 다이얼로그 — 로그인 정보 설정
# ═══════════════════════════════════════════════════════════════

class CredentialDialog(tk.Toplevel):
    def __init__(self, parent: App, site_idx: int):
        super().__init__(parent)
        self.parent = parent
        self.site_idx = site_idx
        site = parent.config_data["sites"][site_idx]
        self.title(f"🔑 로그인 설정 — {site['name']}")
        self.geometry("420x310")
        self.configure(bg=App.BG)
        self.resizable(False, False)
        self.transient(parent)
        self.grab_set()

        c = tk.Frame(self, bg=App.BG, padx=30, pady=25)
        c.pack(fill="both", expand=True)

        creds = site.get("credentials", {})

        tk.Label(c, text=f"사이트: {site['name']}", bg=App.BG, fg=App.ACCENT,
                 font=("맑은 고딕", 11, "bold")).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 15))

        tk.Label(c, text="아이디", bg=App.BG, fg=App.TEXT, font=("맑은 고딕", 10)).grid(row=1, column=0, sticky="w", pady=6)
        self.user_var = tk.StringVar(value=creds.get("username", ""))
        tk.Entry(c, textvariable=self.user_var, width=28, bg=App.ENTRY_BG, fg=App.TEXT,
                 insertbackground=App.TEXT, relief="flat", font=("맑은 고딕", 11)).grid(row=1, column=1, padx=10, ipady=5)

        tk.Label(c, text="비밀번호", bg=App.BG, fg=App.TEXT, font=("맑은 고딕", 10)).grid(row=2, column=0, sticky="w", pady=6)
        self.pw_var = tk.StringVar()
        pw_entry = tk.Entry(c, textvariable=self.pw_var, show="●", width=28, bg=App.ENTRY_BG, fg=App.TEXT,
                            insertbackground=App.TEXT, relief="flat", font=("맑은 고딕", 11))
        pw_entry.grid(row=2, column=1, padx=10, ipady=5)

        # v11.7: 입력한 비밀번호를 눈으로 확인(한/영 상태 실수 방지)
        self.show_pw_var = tk.BooleanVar(value=False)
        tk.Checkbutton(c, text="비밀번호 표시", variable=self.show_pw_var,
                       command=lambda: pw_entry.configure(show="" if self.show_pw_var.get() else "●"),
                       bg=App.BG, fg=App.TEXT2, selectcolor=App.ENTRY_BG, activebackground=App.BG,
                       font=("맑은 고딕", 8)).grid(row=3, column=1, sticky="w", padx=10)

        if creds.get("password_encrypted"):
            saved_pw = get_site_password(site)
            masked = cred_mgr.mask(saved_pw) or "(읽을 수 없음 — 다시 입력하세요)"
            if saved_pw and has_hangul(saved_pw):
                masked += "  ⚠ 한글 포함 — 영문으로 다시 입력하세요"
            tk.Label(c, text=f"현재 저장된 비밀번호: {masked}", bg=App.BG, fg=App.TEXT2,
                     font=("맑은 고딕", 8)).grid(row=4, column=0, columnspan=2, sticky="w", pady=(2, 10))

        btn_f = tk.Frame(c, bg=App.BG)
        btn_f.grid(row=5, column=0, columnspan=2, pady=(15, 0))
        ttk.Button(btn_f, text="💾 저장", style="Green.TButton", command=self._save).pack(side="left", padx=(0, 10))
        ttk.Button(btn_f, text="취소", style="Flat.TButton", command=self.destroy).pack(side="left")

    def _save(self):
        site = self.parent.config_data["sites"][self.site_idx]
        user = self.user_var.get().strip()
        pw = self.pw_var.get().strip()
        if pw:
            pw = confirm_password_input(pw, self)
            if pw is None:
                return

        if user:
            site.setdefault("credentials", {})["username"] = user
        if pw:
            site.setdefault("credentials", {})["password_encrypted"] = cred_mgr.encrypt(pw)

        site["requires_login"] = bool(user)
        save_config(self.parent.config_data)
        self.parent._refresh_site_list()
        messagebox.showinfo("저장 완료", f"'{site['name']}' 로그인 정보가 저장되었습니다.\n암호화: {cred_mgr.method}", parent=self)
        self.destroy()


class TransferPasswordDialog(tk.Toplevel):
    """계정 내보내기/가져오기 암호 입력 (v12.0). result: 입력한 암호 또는 None."""
    MIN_LEN = 4

    def __init__(self, parent, title: str, message: str, confirm: bool = False):
        super().__init__(parent)
        self.result = None
        self.confirm = confirm
        self.title(title)
        self.configure(bg=App.BG)
        self.resizable(False, False)
        self.transient(parent)

        c = tk.Frame(self, bg=App.BG, padx=25, pady=20)
        c.pack(fill="both", expand=True)
        tk.Label(c, text=message, bg=App.BG, fg=App.TEXT, justify="left",
                 font=("맑은 고딕", 10)).grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 12))
        entry_kw = dict(show="●", width=26, bg=App.ENTRY_BG, fg=App.TEXT, insertbackground=App.TEXT,
                        relief="flat", font=("맑은 고딕", 11))
        tk.Label(c, text="암호", bg=App.BG, fg=App.TEXT, font=("맑은 고딕", 10)).grid(row=1, column=0, sticky="w", pady=5)
        self.pw_var = tk.StringVar()
        self.entries = [tk.Entry(c, textvariable=self.pw_var, **entry_kw)]
        self.entries[0].grid(row=1, column=1, padx=10, ipady=4)
        self.pw2_var = tk.StringVar()
        if confirm:
            tk.Label(c, text="암호 확인", bg=App.BG, fg=App.TEXT, font=("맑은 고딕", 10)).grid(row=2, column=0, sticky="w", pady=5)
            self.entries.append(tk.Entry(c, textvariable=self.pw2_var, **entry_kw))
            self.entries[1].grid(row=2, column=1, padx=10, ipady=4)
        self.show_var = tk.BooleanVar(value=False)
        tk.Checkbutton(c, text="암호 표시", variable=self.show_var, command=self._toggle_show,
                       bg=App.BG, fg=App.TEXT2, selectcolor=App.ENTRY_BG, activebackground=App.BG,
                       font=("맑은 고딕", 8)).grid(row=3, column=1, sticky="w", padx=10)
        btn_f = tk.Frame(c, bg=App.BG)
        btn_f.grid(row=4, column=0, columnspan=2, pady=(12, 0))
        ttk.Button(btn_f, text="확인", style="Green.TButton", command=self._ok).pack(side="left", padx=(0, 10))
        ttk.Button(btn_f, text="취소", style="Flat.TButton", command=self.destroy).pack(side="left")
        self.bind("<Return>", lambda e: self._ok())
        self.bind("<Escape>", lambda e: self.destroy())
        self.entries[0].focus_set()
        self.grab_set()
        self.wait_window()

    def _toggle_show(self):
        for e in self.entries:
            e.configure(show="" if self.show_var.get() else "●")

    def _ok(self):
        pw = self.pw_var.get()
        if len(pw) < self.MIN_LEN:
            messagebox.showwarning("암호", f"암호를 {self.MIN_LEN}자 이상 입력하세요.", parent=self)
            return
        if self.confirm and pw != self.pw2_var.get():
            messagebox.showwarning("암호", "암호 확인이 일치하지 않습니다.", parent=self)
            return
        self.result = pw
        self.destroy()


# ═══════════════════════════════════════════════════════════════
# 8. 메인
# ═══════════════════════════════════════════════════════════════

if __name__ == "__main__":
    app = App()
    app.mainloop()
