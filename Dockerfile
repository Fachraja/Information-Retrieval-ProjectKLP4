# Lingkungan PyLucene untuk notebook dan antarmuka Streamlit (image komunitas coady/pylucene)
FROM coady/pylucene:10.0

RUN pip install --no-cache-dir jupyterlab requests beautifulsoup4 lxml Sastrawi tqdm \
    scikit-learn pandas numpy matplotlib ipywidgets openpyxl streamlit

WORKDIR /work
EXPOSE 8888 8501
CMD ["jupyter", "lab", "--ip=0.0.0.0", "--no-browser", "--allow-root"]