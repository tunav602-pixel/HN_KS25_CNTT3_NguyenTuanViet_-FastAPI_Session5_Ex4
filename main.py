from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI()

products = [
    {"id": 1, "code": "SP001", "name": "Keyboard", "price": 500000, "stock": 10},
    {"id": 2, "code": "SP002", "name": "Mouse", "price": 300000, "stock": 5}
]

# Schema định nghĩa đầu vào 
class UpdateProduct(BaseModel):
    code: str = Field(..., min_length=1, description="Mời bạn nhập mã sản phẩm: ")
    name: str = Field(..., min_length=1, description="Mời bạn nhập tên sản phẩm: ")
    price: int = Field(..., gt=0, description="Mời bạn nhập giá (phải lớn hơn 0): ")
    stock: int = Field(..., ge=0, description="Mời bạn nhập stock (>= 0): ")


"""
===================================================================================================
PHẦN 1: PHÂN TÍCH VÀ ĐỀ XUẤT ĐA GIẢI PHÁP
---------------------------------------------------------------------------------------------------
1. Phân tích Input/Output:
   - Input: 
     + Path parameter: product_id (int) gửi trên URL.
     + Request Body: JSON object chứa các trường cần update (code, name, price, stock).
   - Output thành công: Trả về HTTP 200 OK kèm theo Object sản phẩm sau khi đã cập nhật thành công.
   - Output thất bại: 
     + Trả về HTTP 404 Not Found nếu product_id không tồn tại.
     + Trả về HTTP 400 Bad Request nếu mã sản phẩm (code) bị trùng với một sản phẩm KHÁC.

2. Đề xuất giải pháp xử lý:
   - Giải pháp 1 (Duyệt List): Sử dụng vòng lặp (hoặc list comprehension, hàm next()) để duyệt qua 
     từng phần tử trong mảng `products` nhằm tìm kiếm sản phẩm theo ID và kiểm tra trùng mã sản phẩm.
   - Giải pháp 2 (Dùng Dict): Chuyển đổi cấu trúc mảng hiện tại thành một Dictionary với Key là `id` 
     (hoặc `code`). Khi cần tìm kiếm, chỉ cần truy cập trực tiếp qua Key mà không cần duyệt vòng lặp.
===================================================================================================

PHẦN 2: SO SÁNH VÀ LỰA CHỌN GIẢI PHÁP
---------------------------------------------------------------------------------------------------
Tiêu chí           | Giải pháp 1: Duyệt List                 | Giải pháp 2: Dùng Dict
---------------------------------------------------------------------------------------------------
Tốc độ tìm kiếm    | Chậm hơn ở dữ liệu lớn, độ phức tạp O(n)| Cực nhanh, độ phức tạp O(1)
Bộ nhớ             | Tiết kiệm, giữ nguyên cấu trúc mảng     | Tốn thêm bộ nhớ để map lại data cấu trúc mới
Dễ hiểu            | Rất trực quan, gần gũi với người mới    | Phức tạp hơn tí vì phải quản lý Key/Value
Dễ bảo trì         | Dễ bảo trì, đồng bộ tốt với DB dạng SQL | Phải đồng bộ liên tục giữa Dict và List gốc
Bối cảnh phù hợp   | Dữ liệu nhỏ, ít phần tử (như bài này)  | Hệ thống lớn, cần tối ưu tốc độ đọc/ghi cao

KẾT LUẬN LỰA CHỌN: 
Dù giải pháp 2 (Dict) tối ưu hơn về tốc độ cho hệ thống lớn, nhưng với bối cảnh bài tập mô phỏng 
và lượng dữ liệu mock cực kỳ nhỏ (chỉ vài phần tử), GIẢI PHÁP 1 (DUYỆT LIST KẾT HỢP HÀM NEXT) là 
lựa chọn tối ưu nhất vì vừa đảm bảo code ngắn gọn, dễ đọc, dễ hiểu, vừa đáp ứng tốt yêu cầu.
===================================================================================================
"""

@app.put("/products/{product_id}")
def put_product(product_id: int, update_product: UpdateProduct):
    
    # BƯỚC 1: BẪY 1 - Kiểm tra sản phẩm có tồn tại không (Dùng hàm next() nhặt ra phần tử)
    product = next((p for p in products if p["id"] == product_id), None)
    if not product:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Product not found"
        )
        
    # BƯỚC 2: BẪY 2 - Kiểm tra trùng mã sản phẩm (code) với sản phẩm KHÁC
    # Logic đúng: Mã gửi lên đã tồn tại trong mảng VÀ mã đó KHÔNG PHẢI của sản phẩm đang sửa hiện tại
    is_code_dup = any(p["code"] == update_product.code and p["id"] != product_id for p in products)
    if is_code_dup:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Product code already exists"
        )
        
    # BƯỚC 3: Cập nhật dữ liệu mới vào sản phẩm đã tìm thấy
    product['code'] = update_product.code
    product['name'] = update_product.name
    product['price'] = update_product.price
    product['stock'] = update_product.stock
    
    # BƯỚC 4: Trả về Output thành công
    return {
        "message": "Cập nhật sản phẩm thành công",
        "data": product
    }