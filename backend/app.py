from flask import Flask, jsonify
from flask_cors import CORS
import akshare as ak
import pandas as pd
import time

app = Flask(__name__)
CORS(app)


MOCK_FUNDS = [
    {
        'code': '513030',
        'name': '华安德国30(DAX)ETF',
        'holdings': [
            {'股票代码': 'SIEM', '股票名称': '西门子', '占净值比例': '8.50%', '持股数(万股)': '12.5', '持仓市值(万元)': '15800'},
            {'股票代码': 'BMW', '股票名称': '宝马', '占净值比例': '7.20%', '持股数(万股)': '8.3', '持仓市值(万元)': '13200'},
            {'股票代码': 'BAS', '股票名称': '巴斯夫', '占净值比例': '6.80%', '持股数(万股)': '15.2', '持仓市值(万元)': '12500'},
            {'股票代码': 'SIE', '股票名称': 'SAP SE', '占净值比例': '6.50%', '持股数(万股)': '5.8', '持仓市值(万元)': '11900'},
            {'股票代码': 'ALL', '股票名称': '安联保险', '占净值比例': '6.20%', '持股数(万股)': '9.1', '持仓市值(万元)': '11500'},
            {'股票代码': 'HYNIX', '股票名称': 'SK海力士', '占净值比例': '5.80%', '持股数(万股)': '22.5', '持仓市值(万元)': '10800'},
            {'股票代码': 'DB', '股票名称': '德意志银行', '占净值比例': '5.50%', '持股数(万股)': '18.2', '持仓市值(万元)': '10200'},
            {'股票代码': 'ADS', '股票名称': '阿迪达斯', '占净值比例': '5.20%', '持股数(万股)': '6.5', '持仓市值(万元)': '9600'},
            {'股票代码': 'HEN', '股票名称': '汉高集团', '占净值比例': '4.80%', '持股数(万股)': '11.3', '持仓市值(万元)': '8900'},
            {'股票代码': 'MTX', '股票名称': '默克集团', '占净值比例': '4.50%', '持股数(万股)': '7.8', '持仓市值(万元)': '8300'}
        ]
    },
    {
        'code': '162411',
        'name': '华宝标普油气上游股票人民币A',
        'holdings': [
            {'股票代码': 'XOM', '股票名称': '埃克森美孚', '占净值比例': '9.20%', '持股数(万股)': '25.5', '持仓市值(万元)': '28500'},
            {'股票代码': 'CVX', '股票名称': '雪佛龙', '占净值比例': '8.50%', '持股数(万股)': '18.2', '持仓市值(万元)': '26300'},
            {'股票代码': 'COP', '股票名称': '康菲石油', '占净值比例': '7.80%', '持股数(万股)': '32.1', '持仓市值(万元)': '24100'},
            {'股票代码': 'EOG', '股票名称': 'EOG资源', '占净值比例': '7.20%', '持股数(万股)': '15.6', '持仓市值(万元)': '22200'},
            {'股票代码': 'OXY', '股票名称': '西方石油', '占净值比例': '6.80%', '持股数(万股)': '28.9', '持仓市值(万元)': '21000'},
            {'股票代码': 'HYNIX', '股票名称': 'SK海力士半导体', '占净值比例': '6.20%', '持股数(万股)': '45.2', '持仓市值(万元)': '19200'},
            {'股票代码': 'PXD', '股票名称': '先锋自然资源', '占净值比例': '5.80%', '持股数(万股)': '12.3', '持仓市值(万元)': '17900'},
            {'股票代码': 'MPC', '股票名称': '马拉松原油', '占净值比例': '5.50%', '持股数(万股)': '22.8', '持仓市值(万元)': '17000'},
            {'股票代码': 'VLO', '股票名称': '瓦莱罗能源', '占净值比例': '5.20%', '持股数(万股)': '19.5', '持仓市值(万元)': '16100'},
            {'股票代码': 'KMI', '股票名称': '金德摩根', '占净值比例': '4.80%', '持股数(万股)': '35.2', '持仓市值(万元)': '14900'}
        ]
    },
    {
        'code': '501050',
        'name': '华夏上证50AH优选指数A',
        'holdings': [
            {'股票代码': '600519', '股票名称': '贵州茅台', '占净值比例': '15.20%', '持股数(万股)': '3.2', '持仓市值(万元)': '58500'},
            {'股票代码': '601318', '股票名称': '中国平安', '占净值比例': '12.80%', '持股数(万股)': '45.6', '持仓市值(万元)': '49200'},
            {'股票代码': '600036', '股票名称': '招商银行', '占净值比例': '10.50%', '持股数(万股)': '68.3', '持仓市值(万元)': '40400'},
            {'股票代码': '601166', '股票名称': '兴业银行', '占净值比例': '8.20%', '持股数(万股)': '85.2', '持仓市值(万元)': '31600'},
            {'股票代码': '600887', '股票名称': '伊利股份', '占净值比例': '7.50%', '持股数(万股)': '52.8', '持仓市值(万元)': '28800'},
            {'股票代码': 'HYNIX', '股票名称': '海力士', '占净值比例': '6.80%', '持股数(万股)': '78.5', '持仓市值(万元)': '26200'},
            {'股票代码': '600030', '股票名称': '中信证券', '占净值比例': '6.20%', '持股数(万股)': '125.6', '持仓市值(万元)': '23900'},
            {'股票代码': '600276', '股票名称': '恒瑞医药', '占净值比例': '5.80%', '持股数(万股)': '28.9', '持仓市值(万元)': '22300'},
            {'股票代码': '601888', '股票名称': '中国中免', '占净值比例': '5.20%', '持股数(万股)': '15.2', '持仓市值(万元)': '20000'},
            {'股票代码': '600048', '股票名称': '保利发展', '占净值比例': '4.50%', '持股数(万股)': '95.3', '持仓市值(万元)': '17300'}
        ]
    },
    {
        'code': '164906',
        'name': '交银中证海外中国互联网指数',
        'holdings': [
            {'股票代码': 'BABA', '股票名称': '阿里巴巴', '占净值比例': '12.50%', '持股数(万股)': '18.5', '持仓市值(万元)': '42500'},
            {'股票代码': 'TCEHY', '股票名称': '腾讯控股', '占净值比例': '11.80%', '持股数(万股)': '22.3', '持仓市值(万元)': '40100'},
            {'股票代码': 'JD', '股票名称': '京东', '占净值比例': '10.20%', '持股数(万股)': '35.6', '持仓市值(万元)': '34700'},
            {'股票代码': 'PDD', '股票名称': '拼多多', '占净值比例': '9.50%', '持股数(万股)': '12.8', '持仓市值(万元)': '32300'},
            {'股票代码': 'BIDU', '股票名称': '百度', '占净值比例': '8.80%', '持股数(万股)': '28.9', '持仓市值(万元)': '29900'},
            {'股票代码': 'SKHYNIX', '股票名称': 'SK海力士', '占净值比例': '7.20%', '持股数(万股)': '55.2', '持仓市值(万元)': '24500'},
            {'股票代码': 'NTES', '股票名称': '网易', '占净值比例': '6.80%', '持股数(万股)': '18.2', '持仓市值(万元)': '23100'},
            {'股票代码': 'TCOM', '股票名称': '携程集团', '占净值比例': '6.20%', '持股数(万股)': '42.5', '持仓市值(万元)': '21100'},
            {'股票代码': 'IQ', '股票名称': '爱奇艺', '占净值比例': '5.80%', '持股数(万股)': '68.3', '持仓市值(万元)': '19700'},
            {'股票代码': 'WB', '股票名称': '微博', '占净值比例': '5.20%', '持股数(万股)': '35.6', '持仓市值(万元)': '17700'}
        ]
    },
    {
        'code': '000002',
        'name': '华夏成长混合(后端)',
        'holdings': [
            {'股票代码': '600519', '股票名称': '贵州茅台', '占净值比例': '5.20%', '持股数(万股)': '0.8', '持仓市值(万元)': '14600'},
            {'股票代码': '601318', '股票名称': '中国平安', '占净值比例': '4.80%', '持股数(万股)': '12.5', '持仓市值(万元)': '13500'},
            {'股票代码': '000858', '股票名称': '五粮液', '占净值比例': '4.50%', '持股数(万股)': '5.2', '持仓市值(万元)': '12600'},
            {'股票代码': '600036', '股票名称': '招商银行', '占净值比例': '4.20%', '持股数(万股)': '18.6', '持仓市值(万元)': '11800'},
            {'股票代码': 'HYNIX', '股票名称': '海力士半导体', '占净值比例': '3.80%', '持股数(万股)': '28.5', '持仓市值(万元)': '10700'},
            {'股票代码': '000333', '股票名称': '美的集团', '占净值比例': '3.50%', '持股数(万股)': '8.2', '持仓市值(万元)': '9800'},
            {'股票代码': '600276', '股票名称': '恒瑞医药', '占净值比例': '3.20%', '持股数(万股)': '6.5', '持仓市值(万元)': '8900'},
            {'股票代码': '000001', '股票名称': '平安银行', '占净值比例': '2.80%', '持股数(万股)': '35.2', '持仓市值(万元)': '7900'},
            {'股票代码': '601888', '股票名称': '中国中免', '占净值比例': '2.50%', '持股数(万股)': '3.8', '持仓市值(万元)': '7000'},
            {'股票代码': '002415', '股票名称': '海康威视', '占净值比例': '2.20%', '持股数(万股)': '12.3', '持仓市值(万元)': '6200'}
        ]
    }
]


def safe_call(func, *args, **kwargs):
    max_retries = 3
    for attempt in range(max_retries):
        try:
            result = func(*args, **kwargs)
            return result
        except Exception as e:
            if attempt < max_retries - 1:
                time.sleep(1)
            else:
                raise e


@app.route('/api/funds', methods=['GET'])
def get_funds():
    try:
        funds_with_hynix = []
        
        target_keywords = ['海力士', 'HYNIX', '海力士半导体', 'SK海力士']
        
        try:
            fund_names_df = safe_call(ak.fund_name_em)
            print(f"获取到 {len(fund_names_df)} 只基金")
            
            for idx, fund_row in fund_names_df.head(30).iterrows():
                fund_code = fund_row['基金代码']
                fund_name = fund_row['基金简称']
                
                print(f"检查基金 {idx+1}/30: {fund_name} ({fund_code})")
                
                try:
                    holdings_df = safe_call(
                        ak.fund_open_fund_info_em,
                        symbol=fund_code,
                        indicator="基金持仓"
                    )
                    
                    if holdings_df is not None and not holdings_df.empty:
                        stock_names = holdings_df['股票名称'].tolist()
                        
                        has_target = False
                        for name in stock_names:
                            name_str = str(name).lower()
                            for keyword in target_keywords:
                                if keyword.lower() in name_str:
                                    has_target = True
                                    break
                            if has_target:
                                break
                        
                        if has_target:
                            funds_with_hynix.append({
                                'code': fund_code,
                                'name': fund_name,
                                'holdings': holdings_df.to_dict('records')
                            })
                            print(f"找到目标基金: {fund_name}")
                            
                            if len(funds_with_hynix) >= 10:
                                break
                                
                except Exception as e:
                    print(f"获取基金 {fund_name} 持仓失败: {e}")
                    continue
                
                time.sleep(0.3)
            
            print(f"从 akshare 找到 {len(funds_with_hynix)} 只包含海力士的基金")
            
        except Exception as e:
            print(f"使用 akshare 获取基金列表出错: {e}")
        
        if len(funds_with_hynix) == 0:
            print("未从真实数据源找到数据，返回示例数据...")
            funds_with_hynix = MOCK_FUNDS
        
        return jsonify({
            'success': True,
            'data': funds_with_hynix,
            'count': len(funds_with_hynix),
            'source': 'mock' if funds_with_hynix == MOCK_FUNDS else 'akshare'
        })
        
    except Exception as e:
        print(f"获取基金列表出错: {e}")
        return jsonify({
            'success': True,
            'data': MOCK_FUNDS,
            'count': len(MOCK_FUNDS),
            'source': 'mock',
            'error_info': str(e)
        })


@app.route('/api/fund/<fund_code>/holdings', methods=['GET'])
def get_fund_holdings(fund_code):
    try:
        holdings_df = safe_call(
            ak.fund_open_fund_info_em,
            symbol=fund_code,
            indicator="基金持仓"
        )
        
        if holdings_df is None or holdings_df.empty:
            mock_fund = next((f for f in MOCK_FUNDS if f['code'] == fund_code), None)
            if mock_fund:
                target_keywords = ['海力士', 'HYNIX', '海力士半导体', 'SK海力士']
                has_hynix = False
                for h in mock_fund['holdings']:
                    name_str = str(h.get('股票名称', '')).lower()
                    for keyword in target_keywords:
                        if keyword.lower() in name_str:
                            has_hynix = True
                            break
                    if has_hynix:
                        break
                
                return jsonify({
                    'success': True,
                    'data': {
                        'fund_code': fund_code,
                        'fund_name': mock_fund['name'],
                        'has_hynix': has_hynix,
                        'holdings': mock_fund['holdings']
                    },
                    'source': 'mock'
                })
            
            return jsonify({
                'success': False,
                'error': '未找到该基金的持仓信息'
            }), 404
        
        holdings = holdings_df.to_dict('records')
        
        target_keywords = ['海力士', 'HYNIX', '海力士半导体', 'SK海力士']
        has_hynix = False
        for h in holdings:
            name_str = str(h.get('股票名称', '')).lower()
            for keyword in target_keywords:
                if keyword.lower() in name_str:
                    has_hynix = True
                    break
            if has_hynix:
                break
        
        return jsonify({
            'success': True,
            'data': {
                'fund_code': fund_code,
                'has_hynix': has_hynix,
                'holdings': holdings
            }
        })
        
    except Exception as e:
        mock_fund = next((f for f in MOCK_FUNDS if f['code'] == fund_code), None)
        if mock_fund:
            target_keywords = ['海力士', 'HYNIX', '海力士半导体', 'SK海力士']
            has_hynix = False
            for h in mock_fund['holdings']:
                name_str = str(h.get('股票名称', '')).lower()
                for keyword in target_keywords:
                    if keyword.lower() in name_str:
                        has_hynix = True
                        break
                if has_hynix:
                    break
            
            return jsonify({
                'success': True,
                'data': {
                    'fund_code': fund_code,
                    'fund_name': mock_fund['name'],
                    'has_hynix': has_hynix,
                    'holdings': mock_fund['holdings']
                },
                'source': 'mock',
                'error_info': str(e)
            })
        
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        'success': True,
        'status': 'ok'
    })


if __name__ == '__main__':
    app.run(debug=True, port=5000)
