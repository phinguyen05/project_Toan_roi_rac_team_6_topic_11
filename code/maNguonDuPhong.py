import heapq
import sys
import math

# ----------------------------------------------------------------------
## 1. KHAI BÁO CÁC TRƯỜNG HỢP ƯU TIÊN PHỔ BIẾN
# ----------------------------------------------------------------------
PRIORITY_CASES = {
    1: {"name": "Ngắn nhất (Ưu tiên Khoảng cách)", "weights": {'distance': 1.0, 'time': 0.0, 'cost': 0.0}},
    2: {"name": "Nhanh nhất (Ưu tiên Thời gian)", "weights": {'distance': 0.0, 'time': 1.0, 'cost': 0.0}},
    3: {"name": "Rẻ nhất (Ưu tiên Chi phí)", "weights": {'distance': 0.0, 'time': 0.0, 'cost': 1.0}},
    4: {"name": "Tối ưu cân bằng (Đều 3 tiêu chí)", "weights": {'distance': 1/3, 'time': 1/3, 'cost': 1/3}},
    5: {"name": "Tùy chỉnh (Nhập hệ số thủ công)", "weights": {}},
}

# ----------------------------------------------------------------------
## 2. CÁC HÀM XỬ LÝ CHÍNH
# ----------------------------------------------------------------------

def normalize_weights(weights):
    """
    Chuẩn hóa tổng các hệ số (distance, time, cost) về 1.0.
    """
    total = sum(weights.values())

    if math.isclose(total, 0.0, abs_tol=1e-9):
        print("Cảnh báo: Tổng hệ số bằng 0. Đã sử dụng hệ số cân bằng (1/3 mỗi tiêu chí).")
        return {'distance': 1/3, 'time': 1/3, 'cost': 1/3}

    # Chuẩn hóa
    normalized = {k: v / total for k, v in weights.items()}
    return normalized

def calculate_combined_weight(distance, time, cost, weights):
    """
    Tính trọng số tổng hợp dựa trên hệ số quan trọng.

    Xử lý trường hợp đặc biệt: Nếu chỉ có một tiêu chí được ưu tiên tuyệt đối (1.0),
    trả về giá trị GỐC của tiêu chí đó để tránh lỗi dấu phẩy động với dữ liệu cực lớn.
    """
    w1 = weights.get('distance', 0)
    w2 = weights.get('time', 0)
    w3 = weights.get('cost', 0)

    # TRƯỜNG HỢP ĐẶC BIỆT: Ưu tiên tuyệt đối (w=1, w=0, w=0)
    if math.isclose(w1, 1.0) and math.isclose(w2, 0.0) and math.isclose(w3, 0.0):
        return distance
    if math.isclose(w2, 1.0) and math.isclose(w1, 0.0) and math.isclose(w3, 0.0):
        return time
    if math.isclose(w3, 1.0) and math.isclose(w1, 0.0) and math.isclose(w2, 0.0):
        return cost

    # Chi phí tổng thể = w1 * Khoảng cách + w2 * Thời gian + w3 * Chi phí
    combined_weight = w1 * distance + w2 * time + w3 * cost
    return combined_weight

def dijkstra_multi(graph, start_node, end_node, weights):
    """
    Triển khai thuật toán Dijkstra tìm đường đi ngắn nhất với trọng số tổng hợp.
    """
    all_nodes = set(graph.keys())
    for connections in graph.values():
        for neighbor, *data in connections:
            all_nodes.add(neighbor)

    if start_node not in all_nodes or end_node not in all_nodes:
        return [], float('inf')

    distances = {node: float('inf') for node in all_nodes}
    distances[start_node] = 0
    priority_queue = [(0, start_node)]
    predecessors = {}

    while priority_queue:
        current_combined_weight, current_node = heapq.heappop(priority_queue)

        if current_combined_weight > distances[current_node]:
            continue

        if current_node == end_node:
            break

        # SỬ DỤNG TRỌNG SỐ GỐC
        for neighbor, distance_w, time_w, cost_w in graph.get(current_node, []):

            edge_combined_weight = calculate_combined_weight(distance_w, time_w, cost_w, weights)

            new_combined_distance = current_combined_weight + edge_combined_weight

            if new_combined_distance < distances[neighbor]:
                distances[neighbor] = new_combined_distance
                predecessors[neighbor] = current_node
                heapq.heappush(priority_queue, (new_combined_distance, neighbor))

    # Truy vết lộ trình
    route = []
    current = end_node
    if current not in predecessors and current != start_node:
        return [], float('inf')

    while current is not None:
        route.insert(0, current)
        if current == start_node:
            break
        current = predecessors.get(current)
        if current is None and route[0] != start_node:
            return [], float('inf')

    if not route or route[0] != start_node:
        return [], float('inf')

    total_weight = distances.get(end_node, float('inf'))
    return route, total_weight

# ----------------------------------------------------------------------
## 3. CHỨC NĂNG NHẬP DỮ LIỆU TỪ NGƯỜI DÙNG
# ----------------------------------------------------------------------

def get_graph_input():
    """
    Nhận dữ liệu đồ thị từ người dùng thông qua giao diện dòng lệnh.
    """
    graph = {}
    print("\n--- NHẬP DỮ LIỆU ĐỒ THỊ (Mạng lưới đường phố) ---")
    print("Mỗi cạnh gồm 5 thông số theo định dạng:")
    print("  Đỉnh_xuất_phát Đỉnh_đích Khoảng_cách(float) Thời_gian(float) Chi_phí(float)")
    print("  Ví dụ: A B 7.0 15 10")
    print("Nhập 'DONE' khi hoàn tất.")

    while True:
        try:
            line = input("> ").strip()
            if line.upper() == 'DONE':
                break

            parts = line.split()
            if len(parts) != 5:
                print("Lỗi: Vui lòng nhập đủ 5 thông số (u v d t c). Thử lại.")
                continue

            u = parts[0]
            v = parts[1]
            distance = float(parts[2])
            time = float(parts[3])
            cost = float(parts[4])

            # KIỂM TRA: Đảm bảo các giá trị không âm
            if distance < 0 or time < 0 or cost < 0:
                print("Lỗi: Khoảng cách, Thời gian và Chi phí phải là số không âm. Thử lại.")
                continue

            if u not in graph:
                graph[u] = []

            # Thêm cạnh vào danh sách kề
            graph[u].append((v, distance, time, cost))

            # Đảm bảo đỉnh đích cũng tồn tại trong đồ thị
            if v not in graph:
                graph[v] = []

        except ValueError:
            print("Lỗi: Khoảng cách, Thời gian và Chi phí phải là số.")
        except Exception as e:
            print(f"Lỗi không xác định: {e}")

    return graph

def get_parameters_input(graph_nodes):
    """
    Nhận điểm xuất phát, điểm đích và chọn hệ số trọng số từ các trường hợp có sẵn.
    """
    print("\n--- NHẬP THAM SỐ TỐI ƯU ---")

    # 1. Nhập điểm xuất phát và đích
    print(f"Các nút có sẵn: {', '.join(graph_nodes)}")

    start_node = input(f"Nhập ĐIỂM XUẤT PHÁT: ").strip()
    end_node = input(f"Nhập ĐIỂM ĐÍCH: ").strip()

    if start_node not in graph_nodes or end_node not in graph_nodes:
        print("Lỗi: Điểm xuất phát hoặc điểm đích không tồn tại trong đồ thị.")
        return None, None, None

    # 2. Chọn hệ số trọng số
    print("\n--- CHỌN TRƯỜNG HỢP ƯU TIÊN LỘ TRÌNH ---")
    for key, case in PRIORITY_CASES.items():
        if key != 5:
            # Hiển thị các trường hợp có sẵn
            weights_str = " - ".join([f"{v*3:.0f}/3" if v*3 == round(v*3) and v!=0 else f"{v:.2f}" for v in case['weights'].values()])
            print(f"[{key}] {case['name']} (Hệ số D-T-C: {weights_str})")
        else:
            print(f"[{key}] {case['name']}")

    selected_case = None
    weights = {}

    while selected_case not in PRIORITY_CASES:
        try:
            choice = int(input("Nhập số thứ tự trường hợp bạn muốn ưu tiên: ").strip())
            if choice in PRIORITY_CASES:
                selected_case = choice
                break
            else:
                print("Lựa chọn không hợp lệ. Vui lòng nhập số trong danh sách.")
        except ValueError:
            print("Lỗi: Vui lòng nhập một số.")

    if selected_case == 5:
        # Trường hợp tùy chỉnh (ĐÃ SỬA: Bắt buộc nhập lại nếu có giá trị âm hoặc lỗi)
        print("\nNhập HỆ SỐ ƯU TIÊN TÙY CHỈNH (Hệ số phải là số dương):")
        while True:
            try:
                w1 = float(input("Hệ số cho KHOẢNG CÁCH (distance): "))
                w2 = float(input("Hệ số cho THỜI GIAN (time): "))
                w3 = float(input("Hệ số cho CHI PHÍ (cost): "))

                # KIỂM TRA: Đảm bảo hệ số không âm
                if w1 < 0 or w2 < 0 or w3 < 0:
                    print("Lỗi: Hệ số ưu tiên phải là số KHÔNG ÂM. Vui lòng nhập lại.")
                    continue

                weights['distance'] = w1
                weights['time'] = w2
                weights['cost'] = w3
                break # Thoát vòng lặp nếu nhập hợp lệ

            except ValueError:
                print("Lỗi: Hệ số phải là số. Vui lòng nhập lại.")
    else:
        weights = PRIORITY_CASES[selected_case]['weights']

    # 3. Chuẩn hóa hệ số trước khi trả về
    normalized_weights = normalize_weights(weights)

    return start_node, end_node, normalized_weights

# ----------------------------------------------------------------------
## 4. HÀM MAIN THỰC THI CHƯƠNG TRÌNH (ĐÃ SỬA ĐỔI - THÊM VÒNG LẶP CHẠY LẠI)
# ----------------------------------------------------------------------

if __name__ == "__main__":

    # 1. Nhập dữ liệu đồ thị GỐC (Chỉ nhập một lần)
    graph_data = get_graph_input()

    if not graph_data:
        print("Không có dữ liệu đồ thị nào được nhập. Chương trình kết thúc.")
        sys.exit()

    # Lấy danh sách các đỉnh có sẵn
    all_nodes = set(graph_data.keys())
    for connections in graph_data.values():
        for neighbor, *data in connections:
            all_nodes.add(neighbor)

    if not all_nodes:
        print("Đồ thị rỗng. Chương trình kết thúc.")
        sys.exit()

    # BẮT ĐẦU VÒNG LẶP CHÍNH (MAIN LOOP)
    while True:
        print("\n" + "#"*60)
        print(" CHƯƠNG TRÌNH TÌM LỘ TRÌNH ĐA TIÊU CHÍ ")
        print("#"*60)

        # 2. Nhập tham số
        start, end, user_weights = get_parameters_input(list(all_nodes))

        if start is None:
            # Nếu người dùng nhập sai điểm xuất/đích, cho phép họ thử lại
            continue

        # 3. Chạy thuật toán Dijkstra đa mục tiêu
        # CHẠY TRÊN ĐỒ THỊ GỐC (graph_data)
        route, total_combined_weight = dijkstra_multi(graph_data, start, end, user_weights)

        # 4. Hiển thị kết quả
        print("\n" + "="*50)
        print("KẾT QUẢ TỐI ƯU HÓA LỘ TRÌNH ĐA TIÊU CHÍ")
        print("="*50)
        print(f"Điểm xuất phát: **{start}**")
        print(f"Điểm đích: **{end}**")

        # In hệ số đã được chuẩn hóa
        sum_weights = user_weights['distance'] + user_weights['time'] + user_weights['cost']
        print(f"Hệ số ưu tiên CHUẨN HÓA (D-T-C): **{user_weights['distance']:.3f} - {user_weights['time']:.3f} - {user_weights['cost']:.3f}** (Tổng: {sum_weights:.3f})")

        if total_combined_weight != float('inf'):

            # Nếu tổng trọng số là một giá trị cực lớn, in ra cảnh báo.
            if total_combined_weight > 1e10:
                 print("\n**CẢNH BÁO:** Tổng trọng số kết hợp là một giá trị CỰC LỚN.")

            print("\n**1. Lộ trình tối ưu:**")
            print(f"{' -> '.join(route)}")
            print("\n**2. Tổng trọng số kết hợp (Chi phí tổng thể):**")
            print(f"{total_combined_weight:.4f}")

            # Tính toán chi tiết cho lộ trình tối ưu
            total_dist, total_time, total_cost = 0, 0, 0

            for i in range(len(route) - 1):
                u, v = route[i], route[i+1]
                # Tìm trọng số thực tế của cạnh (u, v)
                for neighbor, d, t, c in graph_data.get(u, []):
                    if neighbor == v:
                        total_dist += d
                        total_time += t
                        total_cost += c
                        break

            print("\n**3. Chi phí thực tế của lộ trình tối ưu:**")
            print(f"* Tổng Khoảng cách: **{total_dist:.2f}** (km/đơn vị)")
            print(f"* Tổng Thời gian: **{total_time:.2f}** (phút/đơn vị)")
            print(f"* Tổng Chi phí: **{total_cost:.2f}** ($/đơn vị)")
        else:
            print("\n**Không tìm thấy lộ trình** từ điểm xuất phát đến điểm đích.")

        # HỎI NGƯỜI DÙNG CÓ MUỐN CHẠY LẠI KHÔNG
        print("\n" + "-"*50)
        run_again = input("Bạn có muốn tìm lộ trình khác không? (y/n): ").strip().lower()
        if run_again != 'y':
            print("\nChương trình kết thúc. Tạm biệt!")
            breakn