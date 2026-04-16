import pandas as pd

data = {
    '序号': [1, 2, 3, 4, 5, 6, 7, 8],
    '摘要': ['办公用品', '差旅费', '设备采购', '服务费', '报销', '押金', '退款', '其他'],
    '金额1': [1234.56, 7890.12, 10000.00, 500.50, 0.00, 123456.78, -500.00, 999999999.99],
    '金额2': [100.00, 2000.50, 30000.00, 400000.12, 5000000.99, 60000000.00, 700000000.88, 0.01]
}

df = pd.DataFrame(data)

df.to_excel('test_data.xlsx', index=False, engine='openpyxl')
df.to_csv('test_data.csv', index=False, encoding='utf-8-sig')

print('测试文件已创建:')
print('  - test_data.xlsx')
print('  - test_data.csv')
print('\n测试数据:')
print(df.to_string(index=False))
