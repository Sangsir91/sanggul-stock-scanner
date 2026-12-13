


    
  

elif mode in ["📅 Swing Mingguan", "📅 Swing Trading Mingguan"]:
    header("📅 Swing Trading Mingguan","Horizon beberapa hari hingga beberapa minggu · urutan tier konstruktif, bearish-review, dan WAIT dijelaskan.")
    st.info("Watchlist Swing diperbarui otomatis dari pemantauan khusus 150 saham; tidak bergantung pada Scan 600.")
    auto_snapshot=get_auto_monitor_snapshot()
    w=weekly_candidates(auto_snapshot)
    if w.empty: st.warning("Belum ada kandidat weekly. Pastikan EOD snapshot tersedia dan data weekly dapat diambil.")
    else:
        metric_strip([("Kandidat",str(len(w))), ("Setup positif",str(w.WeeklyStatus.astype(str).str.contains("POSITIVE WEEKLY SETUP").sum())), ("Breakout",str((w.WeeklySetup=="BREAKOUT").sum())), ("Avg R/R",fmt(pd.to_numeric(w.WeeklyRR,errors="coerce").mean(),2))])
        st.markdown('<div class="simple-section-title">📅 6 Saham Swing Trading Mingguan</div><div class="simple-note">Enam kandidat teratas berdasarkan hasil weekly; saham lain tetap tersedia pada daftar lengkap.</div>',unsafe_allow_html=True)
        weekly_cards=[]
        for i,(_,wr) in enumerate(w.head(6).iterrows(),1):
            cr=wr.to_dict()
            cr.update({"CurrentPrice":wr.get("Close",np.nan),"Setup":wr.get("WeeklySetup","—"),"Status":wr.get("WeeklyStatus","WAIT"),"RSI":wr.get("WeeklyRSI",np.nan),"MA20":wr.get("WeeklyMA20",np.nan),"MA50":wr.get("WeeklyMA50",np.nan),"MA200":wr.get("WeeklyMA200",np.nan),"Entry":wr.get("WeeklyEntry",np.nan),"SL":wr.get("WeeklySL",np.nan),"TP1":wr.get("WeeklyTP1",np.nan),"RR":wr.get("WeeklyRR",np.nan),"VolumeRatio":np.nan,"CandlePattern":wr.get("WeeklyCandlePattern","—"),"PriceActionBias":wr.get("WeeklyPriceActionBias","—"),"Structure":wr.get("WeeklyStructure","—"),"BreakoutQuality":wr.get("WeeklyBreakoutQuality","—"),"PAWarnings":wr.get("WeeklyPAWarnings","—")})
            weekly_cards.append(_simple_card(cr,i))
        st.markdown('<div class="simple-grid-cards">'+''.join(weekly_cards)+'</div>',unsafe_allow_html=True)
        show_table(w,["Ticker","WeeklySetup","WeeklyStatus","WeeklyTechnicalStatus","SwingScore","WeeklyCandlePattern","WeeklyPriceActionBias","WeeklyStructure","WeeklyBreakoutQuality","WeeklyPAWarnings","WeeklyRSI","WeeklyMA20","WeeklyMA50","WeeklyMA200","WeeklyEntry","WeeklySL","WeeklyTP1","WeeklyTP2","WeeklyRR","DailySetup","DailyPriceActionBias","DailyCandlePattern","DailyRR","Close"],"📋 Daftar Lengkap Swing Trading Mingguan")
        st.caption("Weekly READY sengaja tidak diterbitkan dari OHLCV saja. Kandidat tetap WATCH/WAIT sampai data harga, trigger, spread, dan kondisi eksekusi terverifikasi. Grafik TradingView dibuka terpisah.")
        ticker=st.selectbox("Pilih saham untuk chart weekly",w.Ticker.tolist(),key="weekly_ticker")
        st.link_button("📈 Buka Chart TradingView Penuh — Weekly ↗", tv_link(ticker,"1W"), use_container_width=False)

elif mode=="🔎 Saham Individu":
    header("🔎 Saham Individu","Ringkasan teknikal + fundamental. Chart lengkap dibuka di TradingView.")
    universe=load_universe(); ticker=st.selectbox("Pilih saham IDX",universe,index=universe.index("BBCA") if "BBCA" in universe else 0)
    d=load_data(ticker,"2y","1d"); a=analyze(d)
    if a is None: st.warning("Data teknikal belum cukup untuk dianalisis."); st.stop()
    live=load_live_prices([ticker]).get(str(ticker).upper(),{})
    for k,src in [("CurrentPrice","price"),("CurrentQuoteTime","time"),("SessionOpen","session_open"),("SessionHigh","session_high"),("SessionLow","session_low"),("IntradayVWAP","intraday_vwap"),("LiveVolumeRatio","live_volume_ratio")]: a[k]=live.get(src,np.nan if k!="CurrentQuoteTime" else "—")
    live_df=apply_live_action_gate(pd.DataFrame([a]),"NEUTRAL / SIDEWAYS")
    if not live_df.empty: a=live_df.iloc[0].to_dict()
    display_last=a.get("CurrentPrice") if pd.notna(a.get("CurrentPrice",np.nan)) else a["Close"]
    metric_strip([("Price",fmt(display_last)),("RSI",fmt(a["RSI"],1)),("MA20",fmt(a["MA20"])),("MA50",fmt(a["MA50"])),("R/R",fmt(a["RR"],2))])
    c1,c2=st.columns(2)
    with c1:
        st.markdown("#### 📈 Technical")
        st.markdown(f'<div class="simple-selected"><b>Trend:</b> {"Bullish" if a["MA20"]>a["MA50"] else "Mixed"}<br>MA20: <b>{fmt(a["MA20"])}</b> · MA50: <b>{fmt(a["MA50"])}</b> · MA200: <b>{fmt(a["MA200"])}</b><br>RSI: <b>{fmt(a["RSI"],1)}</b> · MACD: <b>{fmt(a["MACD"],2)}</b> · Volume: <b>{fmt(a["VolumeRatio"],1)}x</b><br>Support: <b>{fmt(a["Support"])}</b> · Resistance: <b>{fmt(a["Resistance"])}</b></div>',unsafe_allow_html=True)
        st.markdown("#### 🎯 Trade Plan")
        st.markdown(f'<div class="simple-selected">Setup <b>{a["Setup"]}</b> · Entry <b>{fmt(a["Entry"])}</b> · SL <b>{fmt(a["SL"])}</b> · TP1 <b>{fmt(a["TP1"])}</b> · TP2 <b>{fmt(a["TP2"])}</b> · R/R <b>{fmt(a["RR"],2)}</b></div>',unsafe_allow_html=True)
    with c2:
        st.markdown("#### 📊 Fundamental")
        fitems=[]
        for key,label,suf in [("ROE","ROE","%"),("ProfitMargin","Net Margin","%"),("RevenueGrowth","Revenue Growth","%"),("EarningsGrowth","Earnings Growth","%"),("DebtToEquity","Debt/Equity","x"),("PE","P/E","x"),("PB","P/B","x")]:
            if key in a and pd.notna(pd.to_numeric(pd.Series([a.get(key)]),errors="coerce").iloc[0]): fitems.append(f"<div><span>{label}</span><b>{fmt(a.get(key),1)}{suf}</b></div>")
        if fitems: st.markdown('<div class="fund-grid">'+''.join(fitems)+'</div>',unsafe_allow_html=True)
        else: st.info("Data fundamental belum tersedia. Import fundamentals.csv melalui Multi-Factor Data Hub untuk menampilkannya.")
    st.link_button("📈 Buka TradingView Supercharts ↗", tv_link(ticker,"1D"), use_container_width=False)

elif mode in ["🏭 Peluang Sektor", "🏭 Sector Opportunity"]:
    header("🏭 Sector Opportunity","Klik nama sektor untuk melihat daftar saham di dalam sektor tersebut. Ini adalah alat pemetaan peluang, bukan sinyal BUY otomatis.")
    full=active["full"].copy()
    sec=sector_opportunity(full)
    if sec.empty:
        st.info("Belum ada data sektor pada snapshot ini.")
    else:
        metric_strip([("Sektor",str(len(sec))), ("READY",str(int(sec.Ready.sum()))), ("Saham",str(int(sec.Stocks.sum()))), ("Sektor teratas",str(sec.iloc[0].Sector))])

        # Sector selector: each sector is a real clickable button.
        st.markdown("#### 🏭 Pilih Sektor")
        sectors=sec["Sector"].astype(str).tolist()
        if "selected_sector" not in st.session_state or st.session_state.selected_sector not in sectors:
            st.session_state.selected_sector=sectors[0] if sectors else None
        for start in range(0,len(sectors),3):
            cols=st.columns(3)
            for j,sector_name in enumerate(sectors[start:start+3]):
                with cols[j]:
                    prefix="✓ " if st.session_state.selected_sector==sector_name else ""
                    if st.button(prefix+sector_name,key="sector_btn_"+str(start+j),use_container_width=True):
                        st.session_state.selected_sector=sector_name
                        st.rerun()

        selected=st.session_state.get("selected_sector")
        if selected:
            rowsec=sec[sec.Sector==selected].iloc[0]
            stocks=full[full["Ticker"].map(sector_of)==selected].copy()
            st.markdown(f"#### 📋 Saham dalam sektor: **{selected}**")
            metric_strip([
                ("Saham",str(len(stocks))),
                ("READY",str(int((stocks.Status.astype(str).str.upper()=="READY").sum()))),
                ("Avg Opportunity",fmt(rowsec.AvgOpportunity,2)),
                ("Avg R/R",fmt(rowsec.AvgRR,2)),
            ])
            if stocks.empty:
                st.info("Belum ada saham yang terpetakan ke sektor ini.")
            else:
                cols=[c for c in ["Ticker","Status","Setup","Timing","Close","RSI","MACD","VolumeRatio","Support","Resistance","Entry","SL","TP1","TP2","RR","OpportunityScore","QualityScore"] if c in stocks.columns]
                show_table(stocks.sort_values(["Status","OpportunityScore"],ascending=[True,False]),cols,"📋 Buka Daftar Saham Sektor")
                # Quick individual-stock navigation from the selected sector.
                tickers=stocks["Ticker"].astype(str).tolist()
                if tickers:
                    chosen=st.selectbox("Pilih saham untuk analisis individual",tickers,key="sector_stock_"+selected)
                    st.caption("Setelah memilih saham, buka menu **🔎 Saham Individu** untuk melihat ringkasan teknis dan tautan TradingView penuh.")

        show_table(sec,["Sector","Stocks","Ready","ReadyPct","AvgOpportunity","AvgSetup","AvgQuality","AvgRR","AvgRSI","SectorOpportunityScore"],"📋 Buka Tabel Ringkasan Sector Opportunity")
        st.markdown("#### Cara membaca")
        st.caption("Sector Opportunity Score adalah agregasi kualitas/setup/opportunity/RR dari saham yang masuk snapshot. Klik sektor di atas untuk membuka daftar sahamnya; gunakan menu Saham Individu untuk Entry/SL/TP dan konfirmasi market gate.")

elif mode=="🏆 Top 3 Actionable":
    eod_action=snap.get("top3",pd.DataFrame()) if snap else pd.DataFrame()
    eod_meta=snap.get("meta",{}) if snap else {}
    header("🏆 Top 3 Actionable","EOD candidates yang dikunci dari official snapshot + validasi Morning Action. Current Scan tidak mengganti baseline EOD.")
    show_top3_cards(eod_action,eod_meta)
    show_rules()
elif mode=="🟩 Top 10 Opportunity":
    header("🟩 Top 10 Opportunity","Opportunity pool — mobile-first cards; bukan otomatis BUY."); show_top10(opp,m); show_rules()
elif mode=="🟨 Top 50 Focus":
    header("🟨 Top 50 Focus","Focused setup list dengan R/R minimum."); show_top50(focus); show_rules()
elif mode=="🟦 Top 150 Enrich":
    header("🟦 Top 150 Enrich","Quality pool untuk pemantauan lebih luas."); show_top150(enrich); show_rules()

