# Moore Machine Simulator (Đề tài T7 – Ngôn ngữ hình thức)

Chương trình mô phỏng máy Moore, demo bằng máy bán hàng tự động. Chỉ dùng thư viện chuẩn của Python (không cần `pip install`).

## Yêu cầu
- Python 3.9 trở lên. Tkinter có sẵn khi cài Python trên Windows/macOS; trên Ubuntu: `sudo apt install python3-tk`.

## Chạy trong VS Code
1. Mở thư mục dự án (File → Open Folder), cài extension **Python**.
2. Vào **Run and Debug (Ctrl+Shift+D)**, chọn một cấu hình rồi bấm F5:
   - *Giao diện (gui.py)*: mở cửa sổ mô phỏng có sơ đồ trạng thái.
   - *CLI: máy bán hàng, từng bước*: chạy dòng lệnh, bấm Enter để đi từng bước.
   - *Chạy bộ test*: chạy 14 test (12 ca bán hàng + 2 test Mealy).

## Chạy bằng terminal
```
python gui.py
python main.py data/vending_15k.json "5,10,10,10,R"
python main.py data/vending_15k.json "5,5,5" --step
python main.py data/vending_15k.json "" --mealy
python main.py data/broken.json "5,10"          # Validator báo lỗi
python -m unittest -v
```

## Cấu trúc
| Tệp | Vai trò |
|---|---|
| `moore/machine.py` | Mô hình Machine, đọc JSON, **Validator** |
| `moore/simulator.py` | **Thuật toán mô phỏng** (output tại q0, n+1 phần tử), trace |
| `moore/converter.py` | **Moore → Mealy + tối giản** (tinh chỉnh phân hoạch) |
| `main.py` | Giao diện dòng lệnh |
| `gui.py` | Giao diện Tkinter (sơ đồ, chạy từng bước, bảng trace) |
| `data/*.json` | Máy bán hàng, bộ phát hiện 101, máy sai |
| `tests/test_moore.py` | Bộ test case |

## Định dạng máy (JSON)
`alphabet` = Σ, `start` = q0, mỗi trạng thái có `out` = λ(q) và `next` = δ(q, ·).

