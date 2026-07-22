import pandas as pd
import plotly.express as px
import streamlit as st


def analise(base):
    df = pd.read_excel(base, sheet_name="GERAL")
    df.columns = df.columns.str.strip()
    colunas_ = ["RECEITA","INAD 1 A 30 DIAS", "PDD 46 A 75 DIAS"]
    df[colunas_] = df[colunas_].apply(pd.to_numeric, errors="coerce")
    for col in ["RESULTADO (SETOR) - INAD", "RESULTADO (SETOR) - PDD"]:
        if col in df.columns:
            if df[col].dtype == 'object':
                df[col] = df[col].astype(str).str.replace('%', '', regex=False).str.replace(',', '.', regex=False)
            df[col] = pd.to_numeric(df[col], errors="coerce").fillna(0)
        
            if df[col].max() <= 1.0 and df[col].max() > 0:
                df[col] = df[col] * 100
    return df

meta_pdd = 0.12
meta_inad = 0.30

df_ = analise("SEILABASE.xlsx")
revendas = ["CRUZ", "ITAPIPOCA"]
df_revendas = df_[df_["REVENDA"].isin(revendas)].groupby(["REVENDA", "SETOR", "GV", "RESULTADO (SETOR) - INAD", "RESULTADO (SETOR) - PDD"], as_index=False)[["RECEITA", "INAD 1 A 30 DIAS", "PDD 46 A 75 DIAS"]].sum()
df_revendas["% INAD"] = (df_revendas["INAD 1 A 30 DIAS"].div(df_revendas["RECEITA"])).fillna(0) * 100
df_revendas["% PDD"] = (df_revendas["PDD 46 A 75 DIAS"].div(df_revendas["RECEITA"])).fillna(0) * 100

# revendas
opcoes_rev = ["CRUZ", "ITAPIPOCA"]
revenda_sel = st.sidebar.multiselect("Selecione a Revenda:", opcoes_rev, default=opcoes_rev)
df_filtrado = df_revendas[df_revendas["REVENDA"].isin(revenda_sel)].copy()

df_filtrado["COR_INAD"] = df_filtrado["% INAD"].apply(lambda x: "#00B050" if x <= meta_inad else "#FF0000")
df_filtrado["COR_PDD"] = df_filtrado["% PDD"].apply(lambda x: "#00B050" if x <= meta_pdd else "#FF0000")

# setores
df_filtrado["SETORES"] = df_filtrado["SETOR"].astype(str) + ' - ' + df_filtrado["GV"]
opcoes_setores = sorted(df_filtrado["SETORES"].unique())
setores_sel = st.sidebar.multiselect("Selecione os setores:", opcoes_setores, default=opcoes_setores)
df_filtrado2 = df_filtrado[df_filtrado["SETORES"].isin(setores_sel)]


# DATAFRAME - REVENDA

df_revgraf = df_filtrado2.groupby("REVENDA", as_index=False)[["RECEITA", "INAD 1 A 30 DIAS", "PDD 46 A 75 DIAS"]].sum()
df_revgraf["% INAD"] =df_revgraf["INAD 1 A 30 DIAS"].div(df_revgraf["RECEITA"]).fillna(0) * 100
df_revgraf["COR_INAD"] = df_revgraf["% INAD"].apply(
    lambda x: "#00B050" if x <= meta_inad else "#FF0000"
)
df_revgraf["% PDD"] =df_revgraf["PDD 46 A 75 DIAS"].div(df_revgraf["RECEITA"]).fillna(0) * 100
df_revgraf["COR_PDD"] = df_revgraf["% PDD"].apply(
    lambda x: "#00B050" if x <= meta_pdd else "#FF0000"
)

# DATAFRAME - SETOR

df_setorgraf = df_filtrado2.copy()
df_setorgraf["COR_INAD"] = df_setorgraf["RESULTADO (SETOR) - INAD"].apply(
    lambda x: "#00B050" if x <= meta_inad else "#FF0000"
)
df_setorgraf["COR_PDD"] = df_setorgraf["RESULTADO (SETOR) - PDD"].apply(
    lambda x: "#00B050" if x <= meta_pdd else "#FF0000"
)
df_setorgraf_inad = df_setorgraf.sort_values(by="RESULTADO (SETOR) - INAD", ascending=True)
df_setor_pdd = df_setorgraf.sort_values(by="RESULTADO (SETOR) - PDD", ascending=True)

# DATAFRAME - GV
df_gvgraf = df_filtrado2.copy()
opcoes_gv = sorted(df_gvgraf["GV"].unique())
gv_selec = st.sidebar.multiselect("SELECIONE OS GV:", opcoes_gv, default=opcoes_gv)
df_filtrogv = df_gvgraf[df_gvgraf["GV"].isin(gv_selec)]
df_gvgraf2 = df_filtrogv.groupby("GV", as_index=False)[["RECEITA", "INAD 1 A 30 DIAS", "PDD 46 A 75 DIAS"]].sum()
df_gvgraf2["% INAD"] =df_gvgraf2["INAD 1 A 30 DIAS"].div(df_gvgraf2["RECEITA"]).fillna(0) * 100
df_gvgraf2["COR_INAD"] = df_gvgraf2["% INAD"].apply(
    lambda x: "#00B050" if x <= meta_inad else "#FF0000"
)
df_gvgraf2["% PDD"] =df_gvgraf2["PDD 46 A 75 DIAS"].div(df_gvgraf2["RECEITA"]).fillna(0) * 100
df_gvgraf2["COR_PDD"] = df_gvgraf2["% PDD"].apply(
    lambda x: "#00B050" if x <= meta_pdd else "#FF0000"
)



def graficos(df, x_col, y_col, titulo, meta, cor_col, orientation="v"):
    fig = px.bar(df, x=x_col, y=y_col, title=titulo, text=x_col if orientation == "h" else y_col, orientation=orientation)
    if orientation == "h":
     fig.update_traces(texttemplate="%{x:.2f}%",
         textposition="outside",
         marker_color= df[cor_col])
     fig.update_layout(xaxis_ticksuffix="%",
                       bargap=0.3)
    else:
        fig.update_traces(texttemplate="%{y:.2f}%",
        textposition="outside",
        marker_color= df[cor_col],
        width=0.35)

        fig.add_shape(
            type="line",
            x0=0.2,
            x1=0.8,
            y0=meta,
            y1=meta,
            xref="paper",
            yref="y",
            line=dict(color="#030303", width=3)
        )

        fig.add_annotation(
            x=0.5, 
            y=-0.15,
            xref="paper",
            yref="paper",
            text="META",
            showarrow=False,
            font=dict(color="#E07A2A", size=12, family="sans-serif"),
        )
        fig.update_layout(yaxis_tickformat= ".2f",
                 yaxis_ticksuffix="%",
                 yaxis_title=None,
                 xaxis_title=None,
                 plot_bgcolor="white",
                 title_x = 0.5)
        

    fig.update_layout(
         yaxis_title=None,
         xaxis_title=None,
         plot_bgcolor="white",
         title_x = 0.5,
         height=450,           
         legend=dict(
         orientation="h",
         yanchor="top",
         y=-0.2,
         xanchor="center",
         x=0.5
        ))

    return fig


st.set_page_config(layout="wide")
aba_inad, aba_pdd = st.tabs(["Inadimplência", "PDD"])
fig_revenda_inad = graficos(df_revgraf, x_col="REVENDA", y_col="% INAD", titulo="INAD - 1 a 30 dias", meta=meta_inad, cor_col="COR_INAD")
fig_setor_inad = graficos(df_setorgraf_inad, x_col="RESULTADO (SETOR) - INAD", y_col="SETORES", titulo="INAD - SETOR (1 a 30 dias)", meta=meta_inad, cor_col="COR_INAD", orientation="h",)
fig_gv_inad = graficos(df_gvgraf2, x_col="GV", y_col="% INAD", titulo="INAD - GV (1 a 30 dias)", meta=meta_inad, cor_col="COR_INAD")

with aba_inad:
        st.plotly_chart(fig_revenda_inad, use_container_width=True)
        st.plotly_chart(fig_setor_inad, use_container_width=True)
        st.plotly_chart(fig_gv_inad, use_container_width=True)


fig_revenda_pdd = graficos(df_revgraf, x_col="REVENDA", y_col="% PDD", titulo="PDD (46 a 75 dias)", meta=meta_pdd, cor_col="COR_PDD")
fig_setor_pdd = graficos(df_setor_pdd, x_col="RESULTADO (SETOR) - PDD", y_col="SETORES", titulo="PDD - SETOR (46 a 75 dias)", meta=meta_pdd, cor_col="COR_PDD", orientation="h")
fig_gv_pdd = graficos(df_gvgraf2, x_col="GV", y_col="% PDD", titulo="PDD - GV (46 a 75 dias)", meta=meta_pdd, cor_col="COR_PDD")

with aba_pdd:
    col1, col2, col3 = st.columns(3)
    with col1:
        st.plotly_chart(fig_revenda_pdd)
    with col2:
            st.plotly_chart(fig_setor_pdd)
    with col3:
            st.plotly_chart(fig_gv_pdd)