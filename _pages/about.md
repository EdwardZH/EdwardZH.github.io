---
permalink: /
title: ""
excerpt: ""
author_profile: true
redirect_from: 
 - /about/
 - /about.html
---

{% if site.google_scholar_stats_use_cdn %}
{% assign gsDataBaseUrl = "https://cdn.jsdelivr.net/gh/" | append: site.repository | append: "@" %}
{% else %}
{% assign gsDataBaseUrl = "https://raw.githubusercontent.com/" | append: site.repository | append: "/" %}
{% endif %}
{% assign url = gsDataBaseUrl | append: "google-scholar-stats/gs_data_shieldsio.json" %}

<span class='anchor' id='about-me'></span>

Zhenghao Liu (刘正皓), Associate Professor of Northeastern University, is a visiting researcher at Tsinghua University's Natural Language Processing Laboratory (<a href="http://nlp.csai.tsinghua.edu.cn" target="_blank">THUNLP</a>). I obtained my Bachelor's degree in Engineering from Northeastern University in 2016 and was directly admitted to Tsinghua University's State Key Laboratory of Intelligent Technology and Systems as a Ph.D. student, under the supervision of Professor Sun Maosong. My main research interests include natural language processing and information retrieval, and I earned my Ph.D. degree from Tsinghua University in 2021 (<A href="./slides/lzh_thesis.pdf" target="_blank">thesis</A>).

I work with Ge Yu (<a href="https://scholar.google.com/citations?user=HClMOmUAAAAJ" target="_blank">于戈</a>) and Yu Gu (<a href="https://scholar.google.com/citations?user=IDYbTZwAAAAJ" target="_blank">谷峪</a>). I also collaborate with Zhiyuan Liu (<a href="https://scholar.google.com/citations?user=dT0v5u0AAAAJ" target="_blank">刘知远</a>), Chenyan Xiong (<a href="https://scholar.google.com/citations?user=E9BaEBYAAAAJ" target="_blank">熊辰炎</a>), Shuo Wang (<a href="https://scholar.google.com/citations?user=5vm5yAMAAAAJ" target="_blank">王硕</a>), Yukun Yan (<a href="https://scholar.google.com/citations?user=B88nSvIAAAAJ" target="_blank">闫宇坤</a>), Shi Yu (<a href="https://scholar.google.com/citations?user=xcMVPTgAAAAJ" target="_blank">于是</a>), Liner Yang (<a href="https://scholar.google.com/citations?user=mupyk1sAAAAJ" target="_blank">杨麟儿</a>), and Zulong Chen (<a href="https://scholar.google.com/citations?user=nUVmSqUAAAAJ" target="_blank">陈祖龙</a>) from Tsinghua University, Carnegie Mellon University, Beijing Language and Culture University, and Alibaba closely. I have published more than 90 papers at the top international AI conferences with total <a href='https://scholar.google.com/citations?user=4vrZRk0AAAAJ'><img src="https://img.shields.io/endpoint?url={{ url | url_encode }}&logo=Google%20Scholar&labelColor=f6f6f6&color=9cf&style=flat&label=citations"></a>. 

# 🔥 News
- *2026.07*: &nbsp; Our group and ModelBest jointly established the Data Intelligence Joint Laboratory to advance collaborative research and innovation in artificial intelligence and data intelligence technologies!
- *2025.10*: &nbsp; Our paper has been awarded the Best Paper Award at the 2025 International Conference on Advanced Data Mining and Applications (ADMA 2025)! 🏆 
- *2025.06*: &nbsp; Our work (ParamMute) received the Highlight Poster Award 🏆 at YSSNLP 2025! Congratulations! 🎉
- *2025.01*: &nbsp;🎉🎉  <a href="https://github.com/OpenBMB/UltraRAG" target="_blank">UltraRAG 2.0 (MCP version)</a> has been officially released—a modular RAG framework built on the Model Context Protocol with native pipeline control!
- *2024.09*: &nbsp;🎉🎉 We are excited to announce the release of the MiniCPM-RAG LoRA Toolkit, which has already garnered over 320,000 downloads!

# 📖 Education and Employment History
- *Aug, 2021 - Now*, Dept. of Computer Science and Technology (<a href="https://neuir.github.io" target="_blank">NEU-ModelBest Data Intelligence Joint Lab</a>), Northeastern University, Shenyang, China. 
- *Aug, 2016 - Jun, 2021*, Dept. of Computer Science and Technology (<a href="http://nlp.csai.tsinghua.edu.cn" target="_blank">THUNLP Lab</a>), Tsinghua University, Beijing, China. Supervisor: Maosong Sun (<a href="https://scholar.google.com/citations?user=zIgT0HMAAAAJ" target="_blank">孙茂松</a>).
- *Sep, 2012 - Jul, 2016*, Dept. of Computer Science and Technology, Northeastern University, Shenyang, China. 

# 📝 Selected Publications

<em>*</em> indicates equal contribution. <em>#</em> indicates corresponding author.

{% include publications.html selected=true %}

<strong>→ <a href="/publications/">Full publication list (2017–2026)</a></strong>

# 💬 Invited Talks
- *2024.08*, "Introduction to Large Language Models". THUNLP-OpenBMB Summer Course [<A href="https://nlp.csai.tsinghua.edu.cn/summer_class/">link</A>].
- *2023.08*, "Semantic Matching based Retrieval for Multimodal Documents". The 17th China Conference on Knowledge Graph and Semantic Computing (CCKS 2023) [<A href="./slides/CCKS2023.pdf" target="_blank">slides</A>].
- *2021.04*, "From Exact Matching to Semantic Matching: Using neural models for ranking". Hong Kong University of Science and Technology (HKUST) [<A href="./slides/hkust_neuir.pdf" target="_blank">slides</A>].

# 🧑‍🎨 Academic Services
- Session Chair of ACL 2024, MLNLP 2022-2024.
- Web Chair of CCL 2024.
- Publication Chair of ACL 2025, CCL 2025, CCL 2026.
- Poster Chair of WISA 2024.
- Area Chair of NeurIPS, ICML, ACL ARR, ICLR, COLING, ICTIR.
- Conference Review: WebConf, ECAI, AAAI, EACL, COLM.
- Journal Review: TPAMI, TKDE, FCS, IEEE Transactions on Big Data, AI Open, TOIS, Science China.
