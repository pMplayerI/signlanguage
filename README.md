<div align="center">

# Vietnamese Sign Language Recognition

**Nhận dạng ký hiệu tay từ webcam, chuyển thành văn bản tiếng Việt và phát âm kết quả.**

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-Web_App-000000?style=for-the-badge&logo=flask&logoColor=white)
![Socket.IO](https://img.shields.io/badge/Socket.IO-Realtime-010101?style=for-the-badge&logo=socketdotio&logoColor=white)
![YOLOv8](https://img.shields.io/badge/YOLOv8-Detection-111F68?style=for-the-badge)
![OpenCV](https://img.shields.io/badge/OpenCV-Webcam-5C3EE8?style=for-the-badge&logo=opencv&logoColor=white)

[Tổng quan](#tổng-quan) · [Luồng hệ thống](#luồng-hệ-thống) · [Cài đặt](#cài-đặt-và-chạy) · [Cấu trúc](#cấu-trúc-repository) · [Lưu ý](#lưu-ý-về-độ-chính-xác)

</div>

## Tổng quan

Dự án là một ứng dụng web thử nghiệm nhận dạng ngôn ngữ ký hiệu qua webcam. Backend đọc từng khung hình, dùng mô hình YOLOv8 để phát hiện ký hiệu, sau đó ghép các nhãn thành văn bản tiếng Việt. Khi nhận được ký hiệu kết thúc, ứng dụng gửi văn bản đến dịch vụ chuyển văn bản thành giọng nói và phát âm thanh trên trình duyệt.

| Thành phần | Vai trò |
| --- | --- |
| Flask | Phục vụ giao diện web |
| Flask-SocketIO | Truyền ảnh, trạng thái và kết quả theo thời gian thực |
| OpenCV | Đọc webcam, vẽ bounding box và mã hóa khung hình |
| Ultralytics YOLOv8 | Nhận dạng ký hiệu tay bằng model `best.pt` |
| MediaPipe | Hỗ trợ xác định bàn tay khi thu thập dữ liệu |
| Hugging Face Inference API | Tạo giọng nói tiếng Việt từ văn bản |

### Chức năng hiện có

- Bật và tắt camera từ giao diện web.
- Hiển thị luồng webcam đã vẽ bounding box.
- Nhận dạng ký hiệu theo chu kỳ khoảng 3 giây.
- Ghép chữ cái và xử lý các ký hiệu `space`, `delete`, `ok`.
- Chuyển các ký hiệu dấu thành nguyên âm tiếng Việt có dấu.
- Tạo và phát âm thanh sau khi hoàn tất một câu.
- Cung cấp script thu thập, kiểm tra và chỉnh sửa dữ liệu YOLO.

## Luồng hệ thống

```mermaid
flowchart LR
    A[Webcam] --> B[OpenCV]
    B --> C[YOLOv8 best.pt]
    C --> D[Nhãn ký hiệu]
    D --> E[Ghép văn bản tiếng Việt]
    E --> F[Socket.IO]
    F --> G[Giao diện trình duyệt]
    E -->|Ký hiệu ok| H[Hugging Face TTS]
    H --> I[Audio MP3]
    I --> G
```

### Giao tiếp thời gian thực

| Socket event | Hướng | Mục đích |
| --- | --- | --- |
| `on_camera` | Client → Server | Bật hoặc tắt camera |
| `get_img` | Server → Client | Gửi khung hình dạng base64 |
| `get_text` | Server → Client | Cập nhật văn bản nhận dạng |
| `get_deley_time` | Server → Client | Báo trạng thái nhận dạng ON/OFF |
| `phat_thanh` | Client → Server | Yêu cầu tạo âm thanh |
| `audio_complete` | Server → Client | Báo file âm thanh đã sẵn sàng |

## Cài đặt và chạy

### Yêu cầu

- Python 3.10 trở lên.
- Webcam có thể được OpenCV truy cập tại thiết bị số `0`.
- Kết nối Internet cho Socket.IO CDN và Hugging Face TTS.
- Model đã được đặt tại `app/model/best.pt`.

### 1. Tạo môi trường Python

```bash
python -m venv .venv
source .venv/bin/activate
```

Trên Windows:

```powershell
.venv\Scripts\activate
```

### 2. Cài thư viện

Các gói ứng dụng nằm trong `requirements.txt`:

```bash
pip install -r requirements.txt
```

Nếu cần chạy các công cụ thu thập dữ liệu trong `codes/`:

```bash
pip install mediapipe
```

### Chạy nhanh hơn trên CPU (nên làm)

```bash
pip install openvino
yolo export model=app/model/best.pt format=openvino imgsz=640
```

Lệnh tạo thư mục `app/model/best_openvino_model`. Có thư mục này thì ứng dụng tự dùng, không có thì dùng `best.pt`. Đo trên máy ảo 4 vCPU Xeon 2,1 GHz không GPU, 200 ảnh 640x640, chỉ tính bước chạy model: trung vị từ 41 ms còn 26 ms, kết quả trùng với bản gốc. Bộ xử lý máy chủ có AMX thì tự tính bằng số 16 bit, còn 12 ms, nhưng 1 trong 200 ảnh ra ký hiệu khác bản gốc.

### 3. Cấu hình Hugging Face

Ứng dụng đọc Hugging Face access token từ biến môi trường `HF_TOKEN`. Thiết lập token trước khi khởi động ứng dụng:

```bash
export HF_TOKEN="your_hugging_face_token"
```

Trên Windows PowerShell:

```powershell
$env:HF_TOKEN="your_hugging_face_token"
```

Nếu token từng được ghi trực tiếp trong source hoặc chia sẻ công khai, hãy thu hồi token đó trên Hugging Face và tạo token mới.

> Không commit API token mới vào source code.

### 4. Khởi động ứng dụng

Chạy lệnh sau từ thư mục gốc của repository:

```bash
python app/app.py
```

Mở trình duyệt tại:

```text
http://localhost:6969
```

Sau đó chọn **Camera: ON** để bắt đầu nhận dạng và **Camera: OFF** để dừng.

## Xử lý văn bản tiếng Việt

Hàm `conv_vie()` trong `app/index.py` duy trì chuỗi kết quả và diễn giải một số nhãn đặc biệt:

| Nhãn | Kết quả |
| --- | --- |
| `space` | Thêm khoảng trắng |
| `delete` | Xóa ký tự cuối |
| `ok` | Kết thúc câu và yêu cầu phát âm |
| `^`, `@`, `,` | Biến đổi nguyên âm, ví dụ `a → â`, `a → ă`, `o → ơ` |
| `/`, `\`, `?`, `~`, `.` | Thêm lần lượt dấu sắc, huyền, hỏi, ngã, nặng |

Việc biến đổi dấu hiện áp dụng cho ký tự cuối của chuỗi và chỉ bao phủ các nguyên âm đã được định nghĩa trong source.

## Huấn luyện và chuẩn bị dữ liệu

Notebook `codes/yolov8.ipynb` minh họa quy trình huấn luyện YOLOv8 trên Google Colab với dữ liệu nằm trong Google Drive.

| Công cụ | Công dụng |
| --- | --- |
| `codes/collect-data` | Chụp ảnh webcam và tạo nhãn bounding box YOLO |
| `codes/drawlandmark` | Hiển thị landmark bàn tay bằng MediaPipe |
| `codes/resize` | Đưa toàn bộ ảnh JPG trong thư mục hiện tại về 640×640 |
| `codes/changelabel` | Đổi class ID trong các file nhãn |
| `codes/checklabel` | Tìm nhãn có bounding box bằng 0 |
| `codes/createfile` | Tạo nhanh các file nhãn mẫu |
| `codes/splitdata` | Di chuyển một phần nhãn giữa các tập dữ liệu |

Các script này thao tác trực tiếp trên file và sử dụng đường dẫn tương đối hoặc đường dẫn máy cá nhân. Hãy sao lưu dữ liệu và kiểm tra lại đường dẫn trước khi chạy.

## Cấu trúc repository

```text
signlanguage/
├── app/
│   ├── app.py                  # Flask, Socket.IO, webcam và YOLO
│   ├── index.py                # Ghép tiếng Việt và tạo âm thanh
│   ├── model/
│   │   └── best.pt             # Trọng số YOLOv8 đã huấn luyện
│   ├── static/
│   │   ├── css/                # Giao diện
│   │   ├── js/                 # Socket.IO client và xử lý UI
│   │   └── audio.mp3           # File âm thanh đầu ra hiện tại
│   └── view/
│       └── index.html          # Trang web chính
└── codes/
    ├── yolov8.ipynb            # Notebook huấn luyện
    └── ...                     # Công cụ chuẩn bị dữ liệu
```

## Cấu hình triển khai

| Profile | Trạng thái | Ghi chú |
| --- | --- | --- |
| Máy cá nhân có webcam | Phù hợp để thử nghiệm | Backend đọc trực tiếp camera của máy chạy server |
| Server từ xa | Chưa hỗ trợ đầy đủ | Camera phía trình duyệt không được gửi lên server |
| Nhiều người dùng | Chưa an toàn | Trạng thái nhận dạng đang dùng biến global |
| Production | Chưa sẵn sàng | Cần quản lý secret, session, camera và Socket.IO worker |

## Lưu ý về độ chính xác

- Repository chưa cung cấp tập kiểm thử, confusion matrix hoặc chỉ số mAP nên README không đưa ra cam kết về độ chính xác của model.
- Kết quả hiện lấy detection đầu tiên, chưa lọc theo confidence hoặc ổn định nhãn qua nhiều khung hình.
- Camera, chuỗi văn bản và trạng thái phát âm được lưu bằng biến global; các phiên truy cập có thể ảnh hưởng lẫn nhau.
- Luồng camera chưa xử lý đầy đủ trường hợp thiết bị không mở được hoặc không đọc được frame.
- Hàm TTS hiện chưa dùng đúng nội dung đầu vào và đường dẫn ghi audio cần được chuẩn hóa trước khi sử dụng ổn định.
- Một số script dữ liệu được viết cho cấu trúc thư mục cụ thể và cần chỉnh sửa trước khi chạy trên môi trường khác.

## Hướng phát triển

- Tách các cấu hình còn lại sang biến môi trường.
- Thêm `requirements.txt` hoặc `pyproject.toml` để cố định dependency.
- Quản lý trạng thái riêng theo Socket.IO session.
- Nhận webcam từ trình duyệt để hỗ trợ server từ xa.
- Thêm confidence threshold và cơ chế bỏ phiếu nhiều khung hình.
- Bổ sung kiểm thử cho `conv_vie()` và báo cáo đánh giá model.
- Chuẩn hóa pipeline dữ liệu và file cấu hình dataset YOLO.

## Bản quyền

Repository hiện chưa khai báo giấy phép sử dụng. Mọi quyền được bảo lưu cho đến khi có file `LICENSE` cụ thể.
