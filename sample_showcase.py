from datetime import datetime
from typing import Any, Dict, List, Optional

# --- 6 MẪU THẺ HIỂN THỊ TRONG POPUP "XEM MẪU THẺ BÁO CÁO" (0đ API) ---
SHOWCASE_ITEMS: List[Dict[str, Any]] = [
    {
        "key": "language",
        "tab_label": "🌍 Ngoại ngữ",
        "domain": "language",
        "sub_language": "Tiếng Anh",
        "report_type": "monthly",
        "tagline": "Đánh giá đủ 4 kỹ năng Nghe – Nói – Đọc – Viết + tin nhắn Zalo tự nhiên",
        "brand": {
            "center_name": "TRUNG TÂM ANH NGỮ SMART KIDS",
            "primary_color": "#0F766E",
        },
        "class_info": {
            "class_name": "Tiếng Anh Giao Tiếp K4",
            "period": "Tháng 12/2026",
            "teacher_name": "Cô Minh Thư",
            "skill_labels": ["Kỹ năng Nghe", "Kỹ năng Nói", "Kỹ năng Đọc", "Kỹ năng Viết"],
        },
        "renewal": {"next_course_name": "KET Giao Tiếp Nâng Cao L2"},
        "student": {
            "name": "Nguyễn Minh Anh (Bống)",
            "attendance": "8/8",
            "scores": [8.5, 7.5, 9.0, 8.0],
            "badge_title": "Cây Từ Vựng Nhanh Nhạy",
            "highlight": "Tháng này Bống ghi nhớ từ vựng chủ đề rất nhanh và đọc hiểu đoạn ngắn chính xác 9.0/10. Phát âm âm cuối của con đã rõ và tự nhiên hơn hẳn đầu khóa.",
            "improvement": "Khi phát biểu trước cả lớp con còn hơi rụt rè ở câu dài. Cô đang ghép Bống đóng vai hội thoại theo cặp nhỏ để con dạn dĩ hơn mỗi buổi.",
            "parent_action": "Tối nay ba mẹ dành 5 phút cùng Bống nghe 1 đoạn hội thoại ngắn và hỏi lại 3 câu hỏi đơn giản bằng tiếng Anh nhé.",
            "roadmap_pitch": "Hoàn thành đà này, Bống đã sẵn sàng lên lớp KET Giao Tiếp Nâng Cao L2 để bật phản xạ nói tự tin hơn.",
        },
        "zalo_message": (
            "Chào ba mẹ bé Bống ạ, cô Minh Thư gửi ba mẹ thẻ báo cáo tiến độ Tháng 12 của con.\n"
            "Tháng này Bống nhớ từ vựng rất nhanh, đọc hiểu 9.0/10 và phát âm tiến bộ rõ rệt, ba mẹ xem chi tiết trong ảnh đính kèm nhé.\n"
            "Lớp KET Giao Tiếp Nâng Cao L2 đang có ưu đãi 10% học phí khi đăng ký trước 05/01/2027, ba mẹ cần cô giữ chỗ cho Bống cứ nhắn cô ạ!"
        ),
    },
    {
        "key": "trial",
        "tab_label": "✨ Buổi học thử",
        "domain": "stem",
        "sub_language": "",
        "report_type": "trial",
        "tagline": "Mẫu báo cáo gửi ngay sau buổi trải nghiệm để trung tâm chốt đăng ký khóa chính",
        "brand": {
            "center_name": "HỌC VIỆN STEM ROBOTICS ĐÀ NẴNG",
            "primary_color": "#1D4ED8",
        },
        "class_info": {
            "class_name": "Trải Nghiệm Robotics Kids",
            "period": "Buổi học thử (25/12/2026)",
            "teacher_name": "Thầy Quang Huy",
            "skill_labels": ["Tư duy logic", "Thực hành lắp ráp", "Giải quyết vấn đề", "Thuyết trình nhóm"],
        },
        "renewal": {"next_course_name": "Khóa Robotics Sáng Tạo K3"},
        "student": {
            "name": "Trần Minh Khôi",
            "attendance": "1/1",
            "scores": [9.0, 8.5, 8.5, 8.0],
            "badge_title": "Kỹ Sư Nhí Đầy Hứng Khởi",
            "highlight": "Ngay trong buổi trải nghiệm đầu tiên, Minh Khôi đã tự tay lắp hoàn chỉnh xe cảm biến và hiểu rất nhanh cách đặt lệnh rẽ khi gặp vật cản.",
            "improvement": "Lúc thử chạy đường đua con hơi nôn nóng chỉnh thông số. Vào lớp chính thức, thầy sẽ kèm con quy trình kiểm tra từng bước để robot chạy ổn định nhất.",
            "parent_action": "Tối nay ba mẹ nhờ Khôi kể lại cách chiếc xe tự tránh vật cản hôm nay để con hào hứng ôn lại tư duy vừa học nhé.",
            "roadmap_pitch": "Với phản xạ logic 9.0 ngay buổi đầu, Khôi rất hợp vào lớp Robotics Sáng Tạo K3 khai giảng tuần tới.",
        },
        "zalo_message": (
            "Dạ chào ba mẹ bé Minh Khôi, thầy Quang Huy gửi ba mẹ phiếu đánh giá buổi học thử hôm nay của con ạ.\n"
            "Buổi đầu nhưng Khôi bắt nhịp cực nhanh, tự lắp xong xe cảm biến và rất hào hứng lúc chạy thử, ba mẹ xem ảnh đính kèm nhé.\n"
            "Lớp Robotics Sáng Tạo K3 khai giảng tuần tới đang có ưu đãi đăng ký sớm cho học viên học thử, ba mẹ xem qua có cần thầy tư vấn lịch học thì nhắn thầy nha!"
        ),
    },
    {
        "key": "stem",
        "tab_label": "🤖 STEM / Robotics",
        "domain": "stem",
        "sub_language": "",
        "report_type": "monthly",
        "tagline": "Chấm 4 trụ cột Logic – Lắp ráp – Giải quyết vấn đề – Thuyết trình nhóm",
        "brand": {
            "center_name": "TRUNG TÂM STEM ROBOTICS ĐÀ NẴNG",
            "primary_color": "#0F766E",
        },
        "class_info": {
            "class_name": "Robotics Sáng Tạo K2",
            "period": "Tháng 12/2026",
            "teacher_name": "Cô Minh Thư",
            "skill_labels": ["Tư duy logic", "Thực hành lắp ráp", "Giải quyết vấn đề", "Thuyết trình nhóm"],
        },
        "renewal": {"next_course_name": "Robotics Nâng Cao L2"},
        "student": {
            "name": "Trần Gia Bảo",
            "attendance": "7/8",
            "scores": [9.0, 8.5, 8.0, 7.0],
            "badge_title": "Bậc Thầy Lệnh Vòng Lặp",
            "highlight": "Gia Bảo nổi bật với tư duy logic 9.0/10, lắp khung robot nhanh gọn và nắm chắc cấu trúc lệnh vòng lặp để điều khiển cảm biến chính xác.",
            "improvement": "Khi lên trình bày sản phẩm trước lớp con nói còn hơi vội. Cô đang hướng dẫn Bảo chia bài nói thành 3 ý ngắn để con tự tin làm chủ sân khấu hơn.",
            "parent_action": "Cuối tuần ba mẹ dành 5 phút nghe Bảo giới thiệu mô hình robot của con và khen khi con nói chậm, rõ chữ nhé.",
            "roadmap_pitch": "Nền tảng logic vững chắc giúp Gia Bảo sẵn sàng bước lên khóa Robotics Nâng Cao L2 chuyên sâu cảm biến.",
        },
        "zalo_message": (
            "Dạ cô Minh Thư chào ba mẹ bé Gia Bảo, cô gửi ba mẹ thẻ báo cáo tiến độ Tháng 12 của con ạ.\n"
            "Tháng này Bảo làm rất tốt phần tư duy logic và lắp ráp, hiểu nhanh lệnh vòng lặp; ba mẹ xem nhận xét chi tiết trong ảnh nhé.\n"
            "Khóa Robotics Nâng Cao L2 đang có ưu đãi 10% học phí khi đăng ký trước 05/01/2027, ba mẹ cần giữ suất cho Bảo nhắn cô hỗ trợ nha!"
        ),
    },
    {
        "key": "tutoring",
        "tab_label": "📚 Học thuật / Gia sư",
        "domain": "tutoring",
        "sub_language": "",
        "report_type": "monthly",
        "tagline": "Thiết kế gọn gàng cho Gia sư tự do & lớp dạy thêm Toán – Văn – KHTN",
        "brand": {
            "center_name": "LỚP GIA SƯ TOÁN TƯ DUY CÔ MINH THƯ",
            "primary_color": "#4338CA",
        },
        "class_info": {
            "class_name": "Toán Tư Duy Lớp 5",
            "period": "Tháng 12/2026",
            "teacher_name": "Cô Minh Thư",
            "skill_labels": ["Nắm kiến thức", "Kỹ năng vận dụng", "Trình bày bài", "Tự giác học tập"],
        },
        "renewal": {"next_course_name": "Ôn Luyện Chuyên Sâu Học Kỳ II"},
        "student": {
            "name": "Nguyễn Gia Huy",
            "attendance": "8/8",
            "scores": [8.5, 8.0, 7.5, 9.0],
            "badge_title": "Chiến Binh Tự Giác Bền Bỉ",
            "highlight": "Gia Huy đi học đủ 8/8 buổi, giữ tinh thần tự giác 9.0/10 và đã nắm rất chắc các dạng bài tính toán phân số mà không cần nhắc công thức.",
            "improvement": "Ở các bài giải nhiều bước, con đôi khi viết tắt làm sót lời giải. Cô đang rèn Huy gạch đầu dòng từng bước trước khi tính để tránh mất điểm trình bày.",
            "parent_action": "Mỗi tối ba mẹ nhắc Huy dành 5 phút kiểm tra lại phần lời giải và đơn vị ở bài tập về nhà trước khi gấp vở nhé.",
            "roadmap_pitch": "Giữ nhịp học chắc chắn này, Huy sẽ bứt tốc rất tốt khi bước vào giai đoạn Ôn Luyện Chuyên Sâu Học Kỳ II.",
        },
        "zalo_message": (
            "Chào ba mẹ bé Gia Huy ạ, cô Minh Thư gửi ba mẹ thẻ tổng kết tiến độ học Toán Tháng 12 của con.\n"
            "Huy tháng này đi học đều, tinh thần tự giác cao và nắm chắc phần phân số, ba mẹ mở ảnh xem chi tiết 4 tiêu chí của con nhé.\n"
            "Sang đầu tháng tới lớp bắt đầu chương trình Học Kỳ II, cô sẽ tiếp tục kèm sát phần trình bày bài giải cho Huy ạ!"
        ),
    },
    {
        "key": "art",
        "tab_label": "🎨 Mỹ thuật / Vẽ",
        "domain": "art",
        "sub_language": "",
        "report_type": "monthly",
        "tagline": "Nổi bật 4 tiêu chí Bố cục – Màu sắc – Kỹ thuật nét – Tư duy sáng tạo",
        "brand": {
            "center_name": "XƯỞNG MỸ THUẬT SÁNG TẠO SẮC MÀU",
            "primary_color": "#BE123C",
        },
        "class_info": {
            "class_name": "Mỹ Thuật Thiếu Nhi K3",
            "period": "Tháng 12/2026",
            "teacher_name": "Cô Thảo Nguyên",
            "skill_labels": ["Bố cục tranh", "Phối màu sắc", "Kỹ thuật nét", "Tư duy sáng tạo"],
        },
        "renewal": {"next_course_name": "Màu Nước & Bố Cục Nâng Cao"},
        "student": {
            "name": "Nguyễn Bảo Trâm",
            "attendance": "8/8",
            "scores": [8.5, 9.5, 8.0, 9.0],
            "badge_title": "Phù Thủy Gam Màu Ấm",
            "highlight": "Bảo Trâm có cảm thụ màu sắc cực kỳ nổi bật (9.5/10), biết chuyển sắc gam màu ấm rất mềm mại và luôn đưa nhiều chi tiết sáng tạo vào tranh.",
            "improvement": "Ở bước đi nét phác thảo ban đầu con còn nhấn bút hơi nhẹ vì sợ sai. Cô đang luyện cho Trâm các bài ký họa nhanh để nét vẽ dứt khoát hơn.",
            "parent_action": "Cuối tuần ba mẹ trưng bày bức tranh mới nhất của Trâm ở góc học tập và hỏi con câu chuyện đằng sau các nhân vật trong tranh nhé.",
            "roadmap_pitch": "Năng khiếu phối màu tốt là bước đệm tuyệt vời để Trâm lên lớp Màu Nước & Bố Cục Nâng Cao khóa tới.",
        },
        "zalo_message": (
            "Chào ba mẹ bé Bảo Trâm ạ, cô Thảo Nguyên gửi ba mẹ thẻ báo cáo học tập Tháng 12 của con tại xưởng vẽ.\n"
            "Tháng này Trâm tỏa sáng ở phần phối màu (9.5/10) và rất nhiều ý tưởng sáng tạo dễ thương, ba mẹ xem chi tiết trong ảnh nhé.\n"
            "Khóa Màu Nước & Bố Cục Nâng Cao sắp khai giảng đang ưu đãi 10% cho học viên đăng ký sớm, ba mẹ xem qua nha!"
        ),
    },
    {
        "key": "music",
        "tab_label": "🎵 Âm nhạc / Năng khiếu",
        "domain": "music",
        "sub_language": "",
        "report_type": "monthly",
        "tagline": "Đánh giá Kỹ thuật – Cảm âm & Nhịp – Tập trung – Biểu cảm cho Piano/Guitar/Thanh nhạc",
        "brand": {
            "center_name": "TRUNG TÂM ÂM NHẠC GIAI ĐIỆU XANH",
            "primary_color": "#B45309",
        },
        "class_info": {
            "class_name": "Piano Cơ Bản K2",
            "period": "Tháng 12/2026",
            "teacher_name": "Cô Khánh Ly",
            "skill_labels": ["Kỹ thuật thực hành", "Cảm âm & Nhịp", "Độ tập trung", "Biểu cảm thể hiện"],
        },
        "renewal": {"next_course_name": "Piano Đệm Hát & Biểu Diễn L2"},
        "student": {
            "name": "Lê Quỳnh Chi",
            "attendance": "8/8",
            "scores": [8.5, 9.0, 8.5, 9.0],
            "badge_title": "Nghệ Sĩ Giữ Nhịp Tinh Tế",
            "highlight": "Quỳnh Chi giữ nhịp rất vững (9.0/10), chuyển hợp âm mượt mà và thể hiện được sắc thái to – nhỏ đầy cảm xúc khi chơi trọn bản nhạc.",
            "improvement": "Ở những đoạn tiết tấu nhanh, cổ tay phải của con đôi lúc còn hơi gồng. Cô đang cho Chi tập bài thả lỏng ngón 5 phút đầu mỗi buổi.",
            "parent_action": "Mỗi tối ba mẹ mở máy đếm nhịp nhẹ và cổ vũ Quỳnh Chi đàn trọn 1 bản nhạc con thích trong 10 phút nhé.",
            "roadmap_pitch": "Phong độ ổn định cả 4 tiêu chí giúp Quỳnh Chi đủ nền tảng chuyển lên khóa Piano Đệm Hát & Biểu Diễn L2.",
        },
        "zalo_message": (
            "Dạ chào ba mẹ bé Quỳnh Chi, cô Khánh Ly gửi ba mẹ thẻ báo cáo tiến độ học Piano Tháng 12 của con ạ.\n"
            "Tháng này Chi giữ nhịp rất tốt, chuyển hợp âm mượt và biểu cảm tự nhiên lắm, ba mẹ xem chi tiết trong ảnh đính kèm nhé.\n"
            "Khóa Piano Đệm Hát & Biểu Diễn L2 mở đăng ký tuần này, ba mẹ muốn cô giữ khung giờ cũ cho Chi cứ nhắn cô ạ!"
        ),
    },
]

SHOWCASE_BY_KEY = {item["key"]: item for item in SHOWCASE_ITEMS}


def get_showcase_item(key: str) -> Optional[Dict[str, Any]]:
    return SHOWCASE_BY_KEY.get(key)


# --- BỘ BÁO CÁO MẪU DỰNG SẴN CHO 25 HỌC SINH MẪU (CHỐNG ĐỐT CLAUDE TOKEN) ---
PREBUILT_SAMPLE_STUDENTS: Dict[tuple, Dict[str, str]] = {
    # 1. NGOẠI NGỮ (5 bé)
    ("Nguyễn Minh Anh (Bống)", (8.5, 7.5, 9.0, 8.0)): {
        "badge_title": "Cây Từ Vựng Nhanh Nhạy",
        "highlight": "Bống ghi nhớ từ vựng chủ đề rất nhanh và đạt điểm đọc hiểu ấn tượng 9.0/10. Phát âm của con đã rõ ràng và tự nhiên hơn hẳn thời gian đầu.",
        "improvement": "Khi nói trước đông bạn con còn hơi ngại ở câu dài. Giáo viên đang ghép Bống thực hành hội thoại theo cặp nhỏ để con mạnh dạn hơn.",
        "parent_action": "Mỗi tối ba mẹ dành 5 phút hỏi Bống 3 từ mới con thích nhất và cùng con đặt một câu ngắn vui vẻ nhé.",
        "roadmap_pitch": "Giữ nhịp tiếp thu này, Bống sẽ bật phản xạ giao tiếp rất tốt ở chặng học tiếp theo.",
    },
    ("Lê Hoàng Nam", (9.0, 9.0, 8.0, 7.0)): {
        "badge_title": "Gương Mặt Phản Xạ Tự Tin",
        "highlight": "Hoàng Nam có khả năng nghe và phản xạ giao tiếp cực kỳ tự nhiên (9.0/10), luôn hào hứng xung phong tạo năng lượng tích cực cho cả lớp.",
        "improvement": "Khi viết câu con đôi lúc còn vội nên sót lỗi ngữ pháp nhỏ. Giáo viên đang hướng dẫn Nam thói quen đọc soát lại 1 lượt trước khi nộp bài.",
        "parent_action": "Cuối tuần ba mẹ nhờ Nam viết 3 câu ngắn kể về món ăn hoặc trò chơi con thích rồi cùng con đọc to lại nhé.",
        "roadmap_pitch": "Khi cân bằng thêm độ chỉn chu ở kỹ năng viết, Hoàng Nam sẽ bứt phá toàn diện ở khóa nâng cao.",
    },
    ("Phạm Bảo Ngọc", (8.0, 8.5, 8.5, 8.5)): {
        "badge_title": "Ngôi Sao Cân Bằng 4 Kỹ Năng",
        "highlight": "Bảo Ngọc duy trì phong độ rất đều ở cả 4 kỹ năng (8.0–8.5/10), đi học đầy đủ và luôn hoàn thành bài tập cực kỳ cẩn thận.",
        "improvement": "Con có thể nâng thêm ngữ điệu nhấn nhá ở câu dài để phần nói thêm cuốn hút. Giáo viên đang cho Ngọc luyện kỹ thuật đọc đuổi theo audio mẫu.",
        "parent_action": "Tối nay ba mẹ mở 1 đoạn hội thoại ngắn 3 phút để Ngọc nghe và đọc nhại theo đúng ngữ điệu nhé.",
        "roadmap_pitch": "Nền tảng đồng đều giúp Bảo Ngọc sẵn sàng chinh phục lộ trình kiến thức cao hơn sắp tới.",
    },
    ("Trần Đức Khôi", (7.5, 7.0, 7.5, 7.0)): {
        "badge_title": "Tinh Thần Bắt Nhịp Đáng Khen",
        "highlight": "Dù có chút gián đoạn ở đầu chặng nhưng mấy buổi gần đây Đức Khôi tập trung rất tốt và đã nhanh chóng bắt nhịp lại cùng các bạn trong lớp.",
        "improvement": "Vì nghỉ 2 buổi nên vốn từ vựng mới của con hơi mỏng hơn các bạn; giáo viên đang kèm ôn riêng 10 phút đầu giờ để Khôi củng cố chắc bài.",
        "parent_action": "Ba mẹ giúp Khôi giữ lịch đi học đều và dành 5 phút mỗi tối lật lại thẻ từ vựng mới trong vở cùng con nhé.",
        "roadmap_pitch": "Duy trì đà tập trung của những buổi cuối, Đức Khôi sẽ tiến bộ rõ rệt ngay trong kỳ học tới.",
    },
    ("Võ Thảo Vy", (9.5, 8.5, 9.0, 8.5)): {
        "badge_title": "Thủ Lĩnh Hội Thoại Xuất Sắc",
        "highlight": "Thảo Vy đạt điểm nghe hiểu xuất sắc 9.5/10, đọc hiểu chắc chắn 9.0/10 và thể hiện tố chất dẫn dắt nhóm cực tốt trong các phần đóng vai.",
        "improvement": "Con có thể thử thách thêm các cấu trúc câu mở rộng khi diễn đạt ý kiến. Giáo viên đang giao thêm vai trò nhóm trưởng để Vy phát huy tối đa.",
        "parent_action": "Cuối tuần ba mẹ cho Thảo Vy xem 1 video ngắn không phụ đề 5 phút rồi kể lại nội dung bằng lời của con nhé.",
        "roadmap_pitch": "Năng lực nổi trội giúp Thảo Vy hoàn toàn sẵn sàng bứt tốc ở cấp độ nâng cao tiếp theo.",
    },
    # 2. STEM / ROBOTICS (5 bé)
    ("Trần Gia Bảo", (9.0, 8.5, 8.0, 7.0)): {
        "badge_title": "Bậc Thầy Lệnh Vòng Lặp",
        "highlight": "Gia Bảo nổi bật với tư duy logic 9.0/10, lắp khung robot nhanh gọn và nắm chắc lệnh vòng lặp để xử lý nhiệm vụ chính xác.",
        "improvement": "Khi lên thuyết trình sản phẩm trước lớp con nói còn hơi vội. Giáo viên đang hướng dẫn Bảo chia bài nói thành 3 ý ngắn cho mạch lạc hơn.",
        "parent_action": "Tối nay ba mẹ nghe Bảo kể lại nguyên lý hoạt động của robot trong 5 phút và nhắc con nói chậm, rõ chữ nhé.",
        "roadmap_pitch": "Nền tảng logic vững vàng giúp Gia Bảo sẵn sàng tiến lên khóa lập trình cảm biến chuyên sâu hơn.",
    },
    ("Nguyễn Hà My", (8.5, 8.0, 9.0, 9.0)): {
        "badge_title": "Nhà Sáng Chế Tự Tin",
        "highlight": "Hà My ghi điểm tuyệt đối ở tư duy giải quyết vấn đề và thuyết trình (9.0/10), luôn nghĩ ra nhiều cách cải tiến robot độc đáo và trình bày cuốn hút.",
        "improvement": "Ở các khớp cơ khí nhiều chi tiết nhỏ, con chỉ cần siết chốt kỹ hơn một chút để robot chạy thật đầm khi thử tải.",
        "parent_action": "Cuối tuần ba mẹ khuyến khích Hà My vẽ phác thảo 1 ý tưởng robot giúp việc nhà và hỏi con cách vận hành nhé.",
        "roadmap_pitch": "Khả năng sáng tạo nổi bật giúp Hà My rất phù hợp chinh phục các dự án mở rộng ở khóa tiếp theo.",
    },
    ("Đặng Minh Khang", (8.0, 9.5, 8.5, 7.5)): {
        "badge_title": "Kỹ Sư Cơ Khí Kiên Trì",
        "highlight": "Minh Khang cực kỳ khéo tay ở phần lắp ráp cơ khí (9.5/10) và giữ thái độ bình tĩnh, kiên trì tự tìm lỗi khi mô hình chưa chạy như ý.",
        "improvement": "Trong hoạt động nhóm con còn hơi trầm, ít chủ động trao đổi ý tưởng. Giáo viên đang phân công Khang phụ trách phần kỹ thuật để con giao tiếp nhiều hơn.",
        "parent_action": "Ở nhà ba mẹ hỏi Khang xem hôm nay con đã sửa lỗi khó nhất nào trên robot để khích lệ con chia sẻ nhiều hơn nhé.",
        "roadmap_pitch": "Sự khéo léo và kiên trì là nền tảng tuyệt vời để Minh Khang bứt phá ở các dự án Robotics nâng cao.",
    },
    ("Lê Anh Quân", (7.5, 8.0, 7.5, 8.0)): {
        "badge_title": "Chuyên Gia Cảm Biến Nhiệt Huyết",
        "highlight": "Anh Quân rất thích thú với các bài thực hành lắp ráp và lập trình cảm biến, trình bày sản phẩm rõ ràng và tinh thần học tập tích cực.",
        "improvement": "Do vắng 2 buổi nên phần lệnh điều kiện if-else của con chưa thật mượt; giáo viên đang kèm ôn riêng lại dạng bài này cho Quân vào đầu buổi.",
        "parent_action": "Ba mẹ hỗ trợ Quân đi học đều hơn và đố vui con các tình huống 'nếu... thì...' trong sinh hoạt hằng ngày nhé.",
        "roadmap_pitch": "Củng cố xong phần lệnh điều kiện, Anh Quân sẽ bắt nhịp cực nhanh với các bài toán tự động hóa sắp tới.",
    },
    ("Bùi Khánh Linh", (9.0, 8.5, 9.0, 8.5)): {
        "badge_title": "Cộng Sự Toàn Diện Đáng Tin",
        "highlight": "Khánh Linh giữ phong độ xuất sắc và ổn định ở cả 4 kỹ năng (8.5–9.0/10), nắm bài chắc và luôn nhiệt tình hỗ trợ bạn bên cạnh.",
        "improvement": "Con đã đủ vững nền tảng cơ bản; giáo viên đang giao thêm các bài toán tối ưu tốc độ robot để Linh nâng cao phản xạ tư duy.",
        "parent_action": "Ba mẹ dành lời khen cho tinh thần hợp tác của Linh và cùng con xem 1 clip ngắn về ứng dụng robot thực tế nhé.",
        "roadmap_pitch": "Với phong độ xuất sắc này, Khánh Linh hoàn toàn sẵn sàng chinh phục cấp độ Robotics nâng cao tiếp theo.",
    },
    # 3. HỌC THUẬT / GIA SƯ (5 bé)
    ("Nguyễn Gia Huy", (8.5, 8.0, 7.5, 9.0)): {
        "badge_title": "Chiến Binh Tự Giác Bền Bỉ",
        "highlight": "Gia Huy giữ tinh thần tự giác 9.0/10, hiểu rất chắc các dạng bài phân số và làm bài tập cẩn thận theo đúng hướng dẫn.",
        "improvement": "Bước trình bày lời giải của con đôi khi còn ngắn gọn quá mức. Giáo viên đang rèn Huy ghi đủ từng bước trung gian để không mất điểm đáng tiếc.",
        "parent_action": "Mỗi tối ba mẹ nhắc Huy dành 5 phút rà lại lời giải và đơn vị tính trước khi hoàn thành vở bài tập nhé.",
        "roadmap_pitch": "Giữ vững thói quen tự giác này, Gia Huy sẽ bứt tốc rất tốt trong chặng kiến thức tiếp theo.",
    },
    ("Trần Ngọc Diệp", (9.0, 9.0, 8.5, 8.5)): {
        "badge_title": "Tư Duy Nhạy Bén Nổi Bật",
        "highlight": "Ngọc Diệp nắm kiến thức và vận dụng xuất sắc (9.0/10), có thể tự suy luận để giải gọn các bài tập nâng cao rất nhanh.",
        "improvement": "Đôi khi vì làm nhanh nên con đọc lướt đề hơi vội ở các chi tiết đổi đơn vị. Giáo viên đang rèn Diệp gạch chân dữ kiện quan trọng trước khi giải.",
        "parent_action": "Ba mẹ động viên Diệp giữ thói quen đọc lại đề bài 2 lần trước khi đặt bút giải các bài toán nhiều dữ kiện nhé.",
        "roadmap_pitch": "Tốc độ tư duy ấn tượng giúp Ngọc Diệp sẵn sàng thử sức với bộ đề ôn luyện nâng cao sắp tới.",
    },
    ("Lê Minh Triết", (7.5, 7.0, 8.0, 7.5)): {
        "badge_title": "Cẩn Thận Từng Bước Trình Bày",
        "highlight": "Minh Triết nắm tốt các công thức cơ bản và trình bày vở sạch đẹp, rõ ràng (8.0/10), luôn lắng nghe sửa bài rất nghiêm túc.",
        "improvement": "Gặp bài toán lời văn dài con còn hơi lúng túng bước tóm tắt. Giáo viên đang kèm Triết vẽ sơ đồ đoạn thẳng để nhìn ra hướng giải nhanh hơn.",
        "parent_action": "Tối nay ba mẹ cùng Triết đọc 1 bài toán có lời văn và nhờ con gạch 2 ý 'đề cho gì – đề hỏi gì' nhé.",
        "roadmap_pitch": "Khi thành thạo bước phân tích đề, Minh Triết sẽ nâng điểm vận dụng lên rất rõ trong kỳ tới.",
    },
    ("Phạm Khánh An", (8.0, 8.5, 9.0, 9.0)): {
        "badge_title": "Học Viên Chỉn Chu Gương Mẫu",
        "highlight": "Khánh An đạt 9.0/10 ở cả trình bày lẫn tinh thần tự giác, chữ viết đẹp, làm đủ bài về nhà và biết chủ động hỏi ngay chỗ chưa hiểu.",
        "improvement": "Con có thể tăng tốc độ tính nhẩm ở các phép tính cơ bản để dư nhiều thời gian hơn cho câu nâng cao cuối bài.",
        "parent_action": "Ba mẹ khen ngợi sự chủ động của An và chơi đố tính nhẩm nhanh 5 phút cùng con mỗi cuối tuần nhé.",
        "roadmap_pitch": "Sự chỉn chu và chủ động là lợi thế lớn giúp Khánh An học nhẹ nhàng, hiệu quả ở giai đoạn tới.",
    },
    ("Đỗ Hoàng Bách", (7.5, 7.5, 7.0, 7.5)): {
        "badge_title": "Tiếp Thu Nhanh Đầy Tiềm Năng",
        "highlight": "Hoàng Bách tiếp thu bài giảng mới rất nhanh và nắm ý chính tốt trong nửa đầu buổi học, làm đúng các dạng bài mẫu ngay trên lớp.",
        "improvement": "Cuối buổi con hay hơi mất tập trung và nghỉ 2 buổi vừa qua; giáo viên đang chia bài thành từng chặng ngắn 15 phút để Bách giữ nhịp đều hơn.",
        "parent_action": "Ba mẹ giữ lịch học đều và đặt đồng hồ hẹn giờ 15 phút gọn gàng cho mỗi lượt làm bài tập của Bách ở nhà nhé.",
        "roadmap_pitch": "Rèn thêm sức bền tập trung, Hoàng Bách hoàn toàn có thể bật điểm lên mức khá giỏi ngay kỳ sau.",
    },
    # 4. MỸ THUẬT / VẼ (5 bé)
    ("Nguyễn Bảo Trâm", (8.5, 9.5, 8.0, 9.0)): {
        "badge_title": "Phù Thủy Gam Màu Ấm",
        "highlight": "Bảo Trâm có cảm thụ màu sắc cực kỳ tinh tế (9.5/10), phối gam màu ấm rất hài hòa và luôn thổi nhiều chi tiết sáng tạo vào bức tranh.",
        "improvement": "Ở bước đi nét phác thảo con còn hơi dè dặt. Giáo viên đang hướng dẫn Trâm các bài tập thả lỏng cổ tay để đi nét dứt khoát hơn.",
        "parent_action": "Cuối tuần ba mẹ treo tranh của Trâm ở góc học tập và nhờ con kể câu chuyện về các nhân vật trong tranh nhé.",
        "roadmap_pitch": "Năng khiếu phối màu nổi bật là nền tảng tuyệt vời để Bảo Trâm bước lên lớp màu nước nâng cao.",
    },
    ("Trần Nhật Minh", (9.0, 8.0, 8.5, 9.5)): {
        "badge_title": "Họa Sĩ Ý Tưởng Phong Phú",
        "highlight": "Nhật Minh đạt 9.5/10 tư duy sáng tạo và 9.0/10 bố cục, luôn nghĩ ra nhân vật và bối cảnh cực kỳ sinh động không trùng lặp với ai.",
        "improvement": "Ở khâu tô mảng nền cuối giờ con hơi vội nên màu chưa thật đều tay. Giáo viên đang nhắc Minh dành đủ 15 phút cuối để hoàn thiện nền tranh.",
        "parent_action": "Ba mẹ khen ý tưởng độc đáo của Minh và động viên con kiên nhẫn tô kín từng mảng nhỏ thật mượt nhé.",
        "roadmap_pitch": "Trí tưởng tượng giàu hình ảnh giúp Nhật Minh rất phù hợp với các chủ đề sáng tác nâng cao sắp tới.",
    },
    ("Lê Thảo Nhi", (8.0, 8.5, 9.0, 8.0)): {
        "badge_title": "Bàn Tay Đi Nét Tinh Tế",
        "highlight": "Thảo Nhi nổi bật với kỹ thuật đi nét chì và viền cực kỳ đều tay (9.0/10), luôn kiên nhẫn chăm chút từng chi tiết nhỏ trong bài vẽ.",
        "improvement": "Con có thể mạnh dạn thử thêm các cặp màu tương phản để nhân vật chính bật nổi rõ hơn trên nền tranh.",
        "parent_action": "Ba mẹ cùng Thảo Nhi ngắm 1 cuốn sách tranh minh họa cuối tuần và chỉ ra những gam màu con thích nhất nhé.",
        "roadmap_pitch": "Kỹ thuật nét vững chắc sẽ giúp Thảo Nhi tạo ra những tác phẩm có chiều sâu rất đẹp ở khóa tiếp theo.",
    },
    ("Phạm Gia Khánh", (7.5, 8.0, 7.5, 8.5)): {
        "badge_title": "Nhà Sáng Tạo Thế Giới Động Vật",
        "highlight": "Gia Khánh rất say mê các chủ đề động vật và xe cộ, thể hiện tư duy sáng tạo tốt (8.5/10) và phối màu tươi sáng, bắt mắt.",
        "improvement": "Vì nghỉ 2 buổi nên con cần luyện thêm cách canh tỷ lệ mảng chính – phụ; giáo viên đang hướng dẫn Khánh chia khung lưới nhẹ trước khi vẽ.",
        "parent_action": "Ba mẹ giúp Khánh đi học đều và gợi ý con quan sát hình dáng đơn giản của đồ vật quanh nhà trước khi phác thảo nhé.",
        "roadmap_pitch": "Làm chủ thêm bố cục khung hình, các bức tranh chủ đề của Gia Khánh sẽ cực kỳ ấn tượng trong kỳ tới.",
    },
    ("Võ Ngọc Hân", (9.0, 9.0, 8.5, 9.0)): {
        "badge_title": "Họa Sĩ Nhí Toàn Diện",
        "highlight": "Ngọc Hân hoàn thành xuất sắc mọi bài vẽ đúng tiến độ với điểm bố cục, màu sắc và sáng tạo đều đạt 9.0/10, tiếp thu góp ý ánh sáng rất nhanh.",
        "improvement": "Con đã làm rất tốt kỹ thuật cơ bản; giáo viên đang gợi mở thêm kỹ thuật đổ bóng nhiều lớp để tranh của Hân có độ sâu chuyên nghiệp hơn.",
        "parent_action": "Ba mẹ chụp lưu lại bộ sưu tập tranh của Hân theo từng tháng để con thấy rõ sự trưởng thành của mình nhé.",
        "roadmap_pitch": "Phong độ toàn diện giúp Ngọc Hân sẵn sàng chinh phục chất liệu màu nước và sáng tác chủ đề nâng cao.",
    },
    # 5. ÂM NHẠC / NĂNG KHIẾU (5 bé)
    ("Lê Quỳnh Chi", (8.5, 9.0, 8.5, 9.0)): {
        "badge_title": "Nghệ Sĩ Giữ Nhịp Tinh Tế",
        "highlight": "Quỳnh Chi cảm âm và giữ nhịp cực vững (9.0/10), chuyển hợp âm mượt mà và truyền tải được sắc thái biểu cảm rất tự nhiên.",
        "improvement": "Ở những đoạn chạy ngón nhanh cổ tay con hơi căng nhẹ. Giáo viên đang cho Chi khởi động bài thả lỏng cổ tay 5 phút đầu mỗi buổi.",
        "parent_action": "Mỗi tối ba mẹ mở máy đếm nhịp nhẹ và làm khán giả lắng nghe Quỳnh Chi đàn trọn 1 bản nhạc 10 phút nhé.",
        "roadmap_pitch": "Nền tảng cảm âm và biểu cảm tốt giúp Quỳnh Chi sẵn sàng bước lên khóa đệm hát và biểu diễn.",
    },
    ("Nguyễn Anh Khoa", (8.0, 8.5, 7.5, 8.0)): {
        "badge_title": "Cảm Âm Nhạy Bén Sáng Tạo",
        "highlight": "Anh Khoa nhớ giai điệu cực nhanh (8.5/10 cảm âm) và rất hào hứng sáng tạo thêm đoạn biến tấu nhỏ theo cảm nhận riêng của con.",
        "improvement": "Khi tập kỹ thuật chạy ngón đều tay con còn hơi nhanh chán. Giáo viên đang lồng ghép bài luyện ngón vào các giai điệu hoạt hình Khoa thích.",
        "parent_action": "Ba mẹ nhắc Anh Khoa khởi động 5 phút bài chạy ngón chậm trước khi đàn các bản nhạc tự do con yêu thích nhé.",
        "roadmap_pitch": "Kết hợp cảm âm nhạy với kỹ thuật ngón vững, Anh Khoa sẽ tiến bộ rất nhanh ở giai đoạn sắp tới.",
    },
    ("Trần Bảo Châu", (9.0, 8.5, 9.0, 8.5)): {
        "badge_title": "Tư Thế Chuẩn Mực Tập Trung",
        "highlight": "Bảo Châu đọc bản nhạc chính xác, giữ tư thế ngồi và thế tay chuẩn (9.0/10), mức độ tập trung cao cùng lối thể hiện nhẹ nhàng, tinh tế.",
        "improvement": "Con có thể tự tin đẩy âm lượng lớn hơn một chút ở các đoạn cao trào để phần trình diễn thêm giàu năng lượng.",
        "parent_action": "Cuối tuần ba mẹ tổ chức 1 góc biểu diễn nhỏ tại nhà để Bảo Châu tập chơi trọn bài trước cả gia đình nhé.",
        "roadmap_pitch": "Sự tập trung và nền kỹ thuật chuẩn giúp Bảo Châu rất phù hợp lên các tác phẩm trình diễn nâng cao.",
    },
    ("Phạm Đức Anh", (7.5, 8.0, 7.5, 8.0)): {
        "badge_title": "Tai Nghe Nhạc Nhạy Bén",
        "highlight": "Đức Anh có khả năng cảm âm tốt (8.0/10), bắt nhịp nhanh và luôn giữ tinh thần vui vẻ, giàu cảm xúc khi thực hành trên lớp.",
        "improvement": "Do vắng 2 buổi nên phần ghép hai tay của con chưa thật khớp nhịp; giáo viên đang kèm tập tách từng tay chậm trước khi ghép lại.",
        "parent_action": "Ba mẹ hỗ trợ Đức Anh đi học đều và nhắc con tập chậm tay trái 5 phút mỗi ngày để quen nhịp đệm nhé.",
        "roadmap_pitch": "Vượt qua bước ghép hai tay mượt mà, Đức Anh sẽ tự tin chơi trọn vẹn nhiều bản nhạc hay trong kỳ tới.",
    },
    ("Đặng Minh Anh", (8.5, 9.0, 8.5, 9.5)): {
        "badge_title": "Tâm Điểm Sân Khấu Cuốn Hút",
        "highlight": "Minh Anh tỏa sáng với điểm biểu cảm 9.5/10 và cảm âm 9.0/10, cực kỳ tự tin khi trình diễn trước lớp và truyền cảm xúc bài hát rất cuốn hút.",
        "improvement": "Con chỉ cần chú ý giữ tốc độ ổn định ở những đoạn chuyển tiết tấu để toàn bộ bản nhạc đạt độ tròn trịa cao nhất.",
        "parent_action": "Ba mẹ quay lại 1 clip ngắn lúc Minh Anh biểu diễn ở nhà rồi cùng con xem lại và khen những đoạn con làm hay nhé.",
        "roadmap_pitch": "Bản lĩnh sân khấu tự nhiên giúp Minh Anh sẵn sàng tỏa sáng ở các khóa biểu diễn nâng cao sắp tới.",
    },
}


def try_build_sample_reports(
    class_context: Dict[str, Any],
    students: List[Dict[str, Any]],
) -> Optional[List[Dict[str, Any]]]:
    """
    Nếu toàn bộ học viên trong đợt chạy khớp chính xác bộ học sinh mẫu (tên + 4 điểm số),
    trả về ngay báo cáo dựng sẵn chất lượng cao mà KHÔNG gọi Claude API (tốn 0 token).
    """
    if not students:
        return None

    matched: List[Dict[str, Any]] = []
    teacher = (class_context.get("teacher_name") or "Giáo viên").strip()
    period = (class_context.get("period") or "kỳ này").strip()
    next_course = (class_context.get("next_course_name") or "").strip()
    early_bird = (class_context.get("early_bird_note") or "").strip()
    report_type = class_context.get("report_type") or "monthly"

    for st in students:
        key = (st["name"].strip(), tuple(round(float(x), 1) for x in st["scores"]))
        tpl = PREBUILT_SAMPLE_STUDENTS.get(key)
        if not tpl:
            return None

        short_name = st["name"].split("(")[0].strip().split()[-1]
        lines = [
            f"Chào ba mẹ bé {short_name} ạ, {teacher} gửi ba mẹ thẻ báo cáo {period} của con.",
            f"Con thể hiện rất tích cực ({tpl['badge_title']}), ba mẹ mở ảnh đính kèm xem nhận xét chi tiết 4 kỹ năng của con nhé.",
        ]
        if report_type == "trial":
            lines[1] = f"Buổi trải nghiệm hôm nay con rất hào hứng ({tpl['badge_title']}), ba mẹ mở ảnh xem nhận xét chi tiết của con nhé."

        if early_bird and next_course:
            lines.append(f"Lớp {next_course} hiện có {early_bird.lower() if early_bird[0].isupper() else early_bird}, ba mẹ cần giữ chỗ cứ nhắn {teacher} ạ!")
        elif early_bird:
            lines.append(f"Hiện trung tâm có {early_bird.lower() if early_bird[0].isupper() else early_bird}, ba mẹ tham khảo nhé!")
        elif next_course:
            lines.append(f"Chặng tới lớp chuyển sang {next_course}, ba mẹ cần tư vấn thêm lịch học cứ nhắn {teacher} nha!")

        matched.append({
            **st,
            "badge_title": tpl["badge_title"],
            "highlight": tpl["highlight"],
            "improvement": tpl["improvement"],
            "parent_action": tpl["parent_action"],
            "roadmap_pitch": tpl["roadmap_pitch"],
            "zalo_message": "\n".join(lines),
        })

    return matched


def get_today_str() -> str:
    return datetime.now().strftime("%d/%m/%Y")
