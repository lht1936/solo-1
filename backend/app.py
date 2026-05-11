from flask import Flask, jsonify
from flask_cors import CORS
import akshare as ak
import pandas as pd

app = Flask(__name__)
CORS(app)


@app.route('/api/funds', methods=['GET'])
def get_funds():
    try:
        fund_open_fund_info_em_df = ak.fund_open_fund_info_em(symbol="000001", indicator="基金持仓")
        print(fund_open_fund_info_em_df)
        
        fund_em_daily_df = ak.fund_em_open_fund_daily()
        
        funds_with_hynix = []
        
        for _, fund_row in fund_em_daily_df.head(100).iterrows():
            fund_code = fund_row['基金代码']
            fund_name = fund_row['基金简称']
            
            try:
                holdings_df = ak.fund_open_fund_info_em(symbol=fund_code, indicator="基金持仓")
                
                if not holdings_df.empty:
                    holdings_lower = holdings_df['股票名称'].str.lower().to_list()
                    
                    if any('海力士' in name or 'hynix' in name.lower() for name in holdings_lower):
                        funds_with_hynix.append({
                            'code': fund_code,
                            'name': fund_name,
                            'holdings': holdings_df.to_dict('records')
                        })
                        
                        if len(funds_with_hynix) >= 20:
                            break
                            
            except Exception as e:
                continue
        
        return jsonify({
            'success': True,
            'data': funds_with_hynix,
            'count': len(funds_with_hynix)
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@app.route('/api/fund/<fund_code>/holdings', methods=['GET'])
def get_fund_holdings(fund_code):
    try:
        holdings_df = ak.fund_open_fund_info_em(symbol=fund_code, indicator="基金持仓")
        
        if holdings_df.empty:
            return jsonify({
                'success': False,
                'error': '未找到该基金的持仓信息'
            }), 404
        
        holdings = holdings_df.to_dict('records')
        
        has_hynix = any('海力士' in h['股票名称'] or 'hynix' in h['股票名称'].lower() for h in holdings)
        
        return jsonify({
            'success': True,
            'data': {
                'fund_code': fund_code,
                'has_hynix': has_hynix,
                'holdings': holdings
            }
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


if __name__ == '__main__':
    app.run(debug=True, port=5000)
