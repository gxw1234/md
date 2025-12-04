import yaml
import os
FileDirectory =  os.getcwd()
M_CASE_DIR = os.path.join(FileDirectory,'case_data')
def read_yaml(yaml_path):
    with open(yaml_path,encoding='utf-8') as f:
        return_value = yaml.load(f,Loader=yaml.FullLoader)
        return return_value
def read_all_case(path):
    path_case = os.path.join(M_CASE_DIR, path)  # 测试数据路径
    return read_yaml(path_case)
if __name__ == '__main__':
    print(read_all_case('evaluate_demo.yaml'))
