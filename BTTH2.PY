from flask import Flask, request, jsonify
import re

app = Flask(__name__)

assets = [
    {"id": 1, "serial_number": "SN-MAC-01", "model": "MacBook Pro M3", "stock_available": 5, "status": "READY"},
    {"id": 2, "serial_number": "SN-DELL-02", "model": "Dell UltraSharp 27", "stock_available": 10, "status": "READY"},
    {"id": 3, "serial_number": "SN-THINK-03", "model": "ThinkPad X1 Carbon", "stock_available": 0, "status": "REPAIRING"}
]

allocations = [
    {
        "id": 1,
        "asset_id": 1,
        "employee_email": "dev.nguyen@company.com",
        "allocated_quantity": 1,
        "start_date": "2026-07-01",
        "duration_months": 12
    }
]

idAssetTuTang = 4
idAllocationTuTang = 2

@app.route('/assets', methods=['GET'])
def get_assets():
    ketQua = assets.copy()

    keyword = request.args.get('keyword')
    if keyword:
        ketQua = [item for item in ketQua if re.search(keyword, item['serial_number'], re.IGNORECASE) or re.search(keyword, item['model'], re.IGNORECASE)]

    status = request.args.get('status')
    if status:
        ketQua = [item for item in ketQua if item['status'] == status]

    min_stock = request.args.get('min_stock')
    if min_stock:
        min_val = int(min_stock)
        ketQua = [item for item in ketQua if item['stock_available'] >= min_val]

    return jsonify(ketQua)

@app.route('/assets/<int:asset_id>', methods=['GET'])
def get_asset_detail(asset_id):
    taiSan = next((item for item in assets if item['id'] == asset_id), None)
    if not taiSan:
        return jsonify({"message": "Asset not found"}), 404
    return jsonify(taiSan)

@app.route('/assets', methods=['POST'])
def create_asset():
    data = request.get_json()
    global idAssetTuTang

    checkTrung = next((item for item in assets if item['serial_number'] == data.get('serial_number')), None)
    if checkTrung:
        return "Lỗi: serial_number đã tồn tại!", 400
        
    model = data.get('model', '')
    if not model or len(model) < 2 or len(model) > 255:
        return "Lỗi: model phải từ 2 đến 255 ký tự!", 400
        
    if data.get('stock_available', 0) < 0:
        return "Lỗi: stock_available phải >= 0!", 400
        
    mangStatusHopLe = ["READY", "ALLOCATED", "REPAIRING", "SCRAPPED"]
    if data.get('status') not in mangStatusHopLe:
        return "Lỗi: status không hợp lệ!", 400

    taiSanMoi = {
        "id": idAssetTuTang,
        "serial_number": data.get('serial_number'),
        "model": model,
        "stock_available": data.get('stock_available'),
        "status": data.get('status')
    }
    idAssetTuTang += 1
    assets.append(taiSanMoi)
    return jsonify(taiSanMoi), 201

@app.route('/assets/<int:asset_id>', methods=['PUT'])
def update_asset(asset_id):
    data = request.get_json()
    taiSan = next((item for item in assets if item['id'] == asset_id), None)
    
    if not taiSan:
        return jsonify({"message": "Asset not found"}), 404

    if data.get('serial_number'):
        taiSan['serial_number'] = data.get('serial_number')
    if data.get('model'):
        taiSan['model'] = data.get('model')
    if data.get('stock_available') is not None:
        taiSan['stock_available'] = data.get('stock_available')
    if data.get('status'):
        taiSan['status'] = data.get('status')

    return jsonify(taiSan)

@app.route('/assets/<int:asset_id>', methods=['DELETE'])
def delete_asset(asset_id):
    global assets
    taiSan = next((item for item in assets if item['id'] == asset_id), None)
    
    if not taiSan:
        return jsonify({"message": "Asset not found"}), 404

    assets = [item for item in assets if item['id'] != asset_id]
    return jsonify({"message": "Xóa thành công!"})

@app.route('/allocations', methods=['GET'])
def get_allocations():
    return jsonify(allocations)

@app.route('/allocations', methods=['POST'])
def create_allocation():
    data = request.get_json()
    global idAllocationTuTang

    TS = next((item for item in assets if item['id'] == data.get('asset_id')), None)
    
    if not TS:
        return "Lỗi: Thiết bị không tồn tại trong hệ thống!", 400
    if TS['status'] != "READY":
        return "Lỗi: Thiết bị không ở trạng thái READY!", 400
    if data.get('allocated_quantity', 0) <= 0:
        return "Lỗi: Số lượng cấp phát phải lớn hơn 0!", 400
    if data.get('allocated_quantity', 0) > TS['stock_available']:
        return "Lỗi: Số lượng vượt quá tồn kho hiện có!", 400
        
    regexEmail = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
    if not re.match(regexEmail, data.get('employee_email', '')):
        return "Lỗi: Định dạng Email không hợp lệ!", 400
    if data.get('duration_months', 0) < 1 or data.get('duration_months', 0) > 12:
        return "Lỗi: Thời gian mượn phải từ 1 đến 12 tháng!", 400

    TS['stock_available'] = TS['stock_available'] - data.get('allocated_quantity')

    capPhatMoi = {
        "id": idAllocationTuTang,
        "asset_id": data.get('asset_id'),
        "employee_email": data.get('employee_email'),
        "allocated_quantity": data.get('allocated_quantity'),
        "start_date": data.get('start_date'),
        "duration_months": data.get('duration_months')
    }
    idAllocationTuTang += 1
    allocations.append(capPhatMoi)
    return jsonify(capPhatMoi), 201

if __name__ == '__main__':
    app.run(port=3000)