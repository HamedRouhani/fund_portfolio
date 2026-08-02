# chart_generator.py
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import json
from datetime import datetime, timedelta
import warnings
warnings.filterwarnings('ignore')

class ChartGenerator:
    def __init__(self):
        self.color_palette = [
            '#636EFA', '#EF553B', '#00CC96', '#AB63FA', '#FFA15A',
            '#19D3F3', '#FF6692', '#B6E880', '#FF97FF', '#FECB52'
        ]
    
    def detect_date_column(self, df):
        """تشخیص ستون تاریخ در دیتافریم"""
        if isinstance(df.index, pd.DatetimeIndex):
            return None  # از ایندکس استفاده می‌شود
        return None
    
    def detect_numeric_columns(self, df):
        """تشخیص ستون‌های عددی برای نمودار (فقط ستون‌های مبلغ)"""
        numeric_cols = []
        for col in df.columns:
            if '_مبلغ' in col or '_درصد' in col:
                if pd.api.types.is_numeric_dtype(df[col]):
                    numeric_cols.append(col)
        return numeric_cols
    
    def get_asset_names(self, df):
        """استخراج نام دارایی‌ها از ستون‌ها"""
        assets = []
        for col in df.columns:
            if '_مبلغ' in col:
                asset_name = col.replace('_مبلغ', '')
                assets.append(asset_name)
        return assets
    
    def resample_data(self, df, date_col, numeric_cols, period):
        """میانگین‌گیری داده‌ها در بازه‌های زمانی مختلف"""
        if not isinstance(df.index, pd.DatetimeIndex):
            return None, None
        
        if numeric_cols is None:
            numeric_cols = self.detect_numeric_columns(df)
        
        if len(numeric_cols) == 0:
            return None, None
        
        period_map = {
            'daily': 'D',
            'weekly': 'W',
            'monthly': 'M',
            'quarterly': 'Q',
            'semiannual': '6M',
            'yearly': 'Y'
        }
        
        if period not in period_map:
            return None, None
        
        try:
            resampled = df[numeric_cols].resample(period_map[period]).mean()
            resampled = resampled.dropna(how='all')
            return resampled, numeric_cols
        except Exception as e:
            print(f"[ERROR] Resampling failed: {e}")
            return None, None
    
    def create_comparative_histogram(self, df, numeric_cols, title="مقایسه دارایی‌ها"):
        """ایجاد هیستوگرام مقایسه‌ای"""
        if df is None or len(df) == 0 or len(numeric_cols) == 0:
            return None
        
        # فقط ستون‌های مبلغ را انتخاب کنید
        amount_cols = [col for col in numeric_cols if '_مبلغ' in col]
        if len(amount_cols) == 0:
            return None
        
        # محدود به 10 دارایی
        cols_to_show = amount_cols[:10]
        
        fig = go.Figure()
        
        for i, col in enumerate(cols_to_show):
            color_idx = i % len(self.color_palette)
            asset_name = col.replace('_مبلغ', '')
            fig.add_trace(go.Bar(
                x=df.index,
                y=df[col],
                name=asset_name,
                marker_color=self.color_palette[color_idx],
                opacity=0.8,
                hovertemplate='<b>%{x}</b><br>%{fullData.name}: %{y:,.0f}<extra></extra>'
            ))
        
        fig.update_layout(
            title=dict(
                text=title,
                font=dict(size=18, family="Tahoma")
            ),
            xaxis=dict(
                title="تاریخ",
                titlefont=dict(size=14),
                tickfont=dict(size=12),
                tickangle=45
            ),
            yaxis=dict(
                title="مبلغ (میلیون ریال)",
                titlefont=dict(size=14),
                tickfont=dict(size=12),
                gridcolor='rgba(128, 128, 128, 0.2)'
            ),
            barmode='group',
            bargap=0.15,
            bargroupgap=0.1,
            legend=dict(
                orientation='h',
                yanchor='bottom',
                y=1.02,
                xanchor='right',
                x=1,
                font=dict(size=12)
            ),
            hovermode='x unified',
            plot_bgcolor='white',
            paper_bgcolor='white',
            height=500,
            margin=dict(l=50, r=50, t=80, b=100)
        )
        
        return fig.to_html(full_html=False, include_plotlyjs='cdn')
    
    def create_pie_chart(self, df, numeric_cols, title="ترکیب دارایی‌ها"):
        """ایجاد نمودار دایره‌ای برای آخرین دوره"""
        if df is None or len(df) == 0 or len(numeric_cols) == 0:
            return None
        
        # فقط ستون‌های مبلغ را انتخاب کنید
        amount_cols = [col for col in numeric_cols if '_مبلغ' in col]
        if len(amount_cols) == 0:
            return None
        
        # استفاده از آخرین ردیف
        last_row = df.iloc[-1]
        cols_to_show = amount_cols[:10]
        
        values = []
        labels = []
        for col in cols_to_show:
            val = last_row[col]
            if pd.notna(val) and val > 0:
                asset_name = col.replace('_مبلغ', '')
                values.append(val)
                labels.append(asset_name)
        
        if len(values) == 0:
            return None
        
        fig = go.Figure(data=[go.Pie(
            labels=labels,
            values=values,
            textinfo='label+percent',
            textposition='auto',
            hoverinfo='label+value+percent',
            marker=dict(
                colors=self.color_palette[:len(labels)],
                line=dict(color='white', width=2)
            )
        )])
        
        fig.update_layout(
            title=dict(
                text=f"{title} (آخرین دوره)",
                font=dict(size=16, family="Tahoma")
            ),
            height=450,
            margin=dict(l=20, r=20, t=50, b=20),
            legend=dict(
                orientation='h',
                yanchor='bottom',
                y=-0.1,
                xanchor='center',
                x=0.5
            )
        )
        
        return fig.to_html(full_html=False, include_plotlyjs='cdn')
    
    def create_trend_chart(self, df, numeric_cols, title="روند تغییرات"):
        """ایجاد نمودار روند تغییرات"""
        if df is None or len(df) < 2 or len(numeric_cols) == 0:
            return None
        
        # فقط ستون‌های مبلغ را انتخاب کنید
        amount_cols = [col for col in numeric_cols if '_مبلغ' in col]
        if len(amount_cols) == 0:
            return None
        
        cols_to_show = amount_cols[:6]
        
        fig = go.Figure()
        
        for i, col in enumerate(cols_to_show):
            color_idx = i % len(self.color_palette)
            asset_name = col.replace('_مبلغ', '')
            fig.add_trace(go.Scatter(
                x=df.index,
                y=df[col],
                name=asset_name,
                mode='lines+markers',
                line=dict(width=2),
                marker=dict(size=6, color=self.color_palette[color_idx]),
                hovertemplate='<b>%{x}</b><br>%{fullData.name}: %{y:,.0f}<extra></extra>'
            ))
        
        fig.update_layout(
            title=dict(
                text=title,
                font=dict(size=18, family="Tahoma")
            ),
            xaxis=dict(
                title="تاریخ",
                titlefont=dict(size=14),
                tickfont=dict(size=12),
                tickangle=45
            ),
            yaxis=dict(
                title="مبلغ (میلیون ریال)",
                titlefont=dict(size=14),
                tickfont=dict(size=12),
                gridcolor='rgba(128, 128, 128, 0.2)'
            ),
            legend=dict(
                orientation='h',
                yanchor='bottom',
                y=1.02,
                xanchor='right',
                x=1,
                font=dict(size=12)
            ),
            hovermode='x unified',
            plot_bgcolor='white',
            paper_bgcolor='white',
            height=450,
            margin=dict(l=50, r=50, t=80, b=100)
        )
        
        return fig.to_html(full_html=False, include_plotlyjs='cdn')
    
    def generate_all_charts(self, df, fund_name):
        """تولید تمام نمودارها برای یک صندوق"""
        if df is None or len(df) == 0:
            return None
        
        # اطمینان از اینکه ایندکس از نوع تاریخ است
        if not isinstance(df.index, pd.DatetimeIndex):
            return None
        
        numeric_cols = self.detect_numeric_columns(df)
        
        if len(numeric_cols) == 0:
            return None
        
        charts = {}
        periods = ['daily', 'weekly', 'monthly', 'quarterly', 'semiannual', 'yearly']
        period_names = {
            'daily': 'روزانه',
            'weekly': 'هفتگی',
            'monthly': 'ماهانه',
            'quarterly': 'فصلی',
            'semiannual': 'شش ماهه',
            'yearly': 'سالانه'
        }
        
        for period in periods:
            resampled_data, cols = self.resample_data(df, None, numeric_cols, period)
            if resampled_data is not None and len(resampled_data) > 0:
                charts[period] = {
                    'name': period_names[period],
                    'data': resampled_data,
                    'histogram': self.create_comparative_histogram(
                        resampled_data, 
                        cols,
                        f"مقایسه دارایی‌ها - میانگین {period_names[period]}"
                    ),
                    'pie': self.create_pie_chart(
                        resampled_data,
                        cols,
                        f"ترکیب دارایی‌ها - {period_names[period]}"
                    ),
                    'trend': self.create_trend_chart(
                        resampled_data,
                        cols,
                        f"روند تغییرات - {period_names[period]}"
                    ),
                    'columns': cols,
                    'row_count': len(resampled_data)
                }
        
        return charts