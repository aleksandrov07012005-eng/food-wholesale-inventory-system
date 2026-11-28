--
-- PostgreSQL database dump
--

\restrict USbWKM7PWbIkzTntDbNtUnrG8fJ4PRuFZ5U2fbX3gLSNwq45RbB3sMQ5lLfxiJr

-- Dumped from database version 18.0
-- Dumped by pg_dump version 18.0

-- Started on 2026-11-28 23:58:23

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET transaction_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- TOC entry 222 (class 1259 OID 36218)
-- Name: Admin; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Admin" (
    id integer NOT NULL,
    email character varying(255) NOT NULL,
    full_name character varying(255) NOT NULL,
    password_hash character varying(255) NOT NULL,
    role character varying(32) NOT NULL,
    is_active boolean DEFAULT true NOT NULL,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT "Admin_role_check" CHECK (((role)::text = ANY ((ARRAY['Складской персонал'::character varying, 'Коммерческий отдел'::character varying, 'Руководитель'::character varying, 'Системный администратор'::character varying])::text[])))
);


ALTER TABLE public."Admin" OWNER TO postgres;

--
-- TOC entry 221 (class 1259 OID 36217)
-- Name: Admin_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public."Admin" ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public."Admin_id_seq"
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 228 (class 1259 OID 36267)
-- Name: Batch; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Batch" (
    id integer NOT NULL,
    product_id integer NOT NULL,
    supplier_id integer NOT NULL,
    location_id integer NOT NULL,
    batch_number character varying(100) NOT NULL,
    quantity integer NOT NULL,
    production_date date NOT NULL,
    expiry_date date NOT NULL,
    status character varying(32) DEFAULT 'Принят'::character varying NOT NULL,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT "Batch_quantity_check" CHECK ((quantity >= 0)),
    CONSTRAINT "Batch_status_check" CHECK (((status)::text = ANY ((ARRAY['Принят'::character varying, 'На хранении'::character varying, 'В комплектации'::character varying, 'Отгружен'::character varying, 'Заблокирован'::character varying, 'Списан'::character varying])::text[]))),
    CONSTRAINT chk_batch_dates CHECK ((expiry_date > production_date))
);


ALTER TABLE public."Batch" OWNER TO postgres;

--
-- TOC entry 227 (class 1259 OID 36266)
-- Name: Batch_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public."Batch" ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public."Batch_id_seq"
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 234 (class 1259 OID 36341)
-- Name: Forecast; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Forecast" (
    id integer NOT NULL,
    product_id integer NOT NULL,
    target_date date NOT NULL,
    predicted_demand integer NOT NULL,
    model_version character varying(50) NOT NULL,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT "Forecast_predicted_demand_check" CHECK ((predicted_demand >= 0))
);


ALTER TABLE public."Forecast" OWNER TO postgres;

--
-- TOC entry 233 (class 1259 OID 36340)
-- Name: Forecast_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public."Forecast" ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public."Forecast_id_seq"
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 240 (class 1259 OID 36405)
-- Name: InventoryTransaction; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."InventoryTransaction" (
    id integer NOT NULL,
    batch_id integer NOT NULL,
    user_id integer NOT NULL,
    type character varying(32) NOT NULL,
    quantity integer NOT NULL,
    transaction_date timestamp with time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT "InventoryTransaction_quantity_check" CHECK ((quantity > 0)),
    CONSTRAINT "InventoryTransaction_type_check" CHECK (((type)::text = ANY ((ARRAY['Приёмка'::character varying, 'Размещение'::character varying, 'Комплектация'::character varying, 'Отгрузка'::character varying, 'Блокировка'::character varying, 'Списание'::character varying])::text[])))
);


ALTER TABLE public."InventoryTransaction" OWNER TO postgres;

--
-- TOC entry 239 (class 1259 OID 36404)
-- Name: InventoryTransaction_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public."InventoryTransaction" ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public."InventoryTransaction_id_seq"
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 230 (class 1259 OID 36305)
-- Name: Order; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Order" (
    id integer NOT NULL,
    type character varying(32) NOT NULL,
    status character varying(32) DEFAULT 'Новый'::character varying NOT NULL,
    created_by integer NOT NULL,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT "Order_status_check" CHECK (((status)::text = ANY ((ARRAY['Новый'::character varying, 'В комплектации'::character varying, 'Отгружен'::character varying, 'Отменён'::character varying])::text[]))),
    CONSTRAINT "Order_type_check" CHECK (((type)::text = ANY ((ARRAY['Отгрузка'::character varying, 'Закупка'::character varying])::text[])))
);


ALTER TABLE public."Order" OWNER TO postgres;

--
-- TOC entry 238 (class 1259 OID 36380)
-- Name: OrderItem; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."OrderItem" (
    id integer NOT NULL,
    order_id integer NOT NULL,
    product_id integer NOT NULL,
    quantity integer NOT NULL,
    price numeric(10,2) NOT NULL,
    CONSTRAINT "OrderItem_price_check" CHECK ((price >= (0)::numeric)),
    CONSTRAINT "OrderItem_quantity_check" CHECK ((quantity > 0))
);


ALTER TABLE public."OrderItem" OWNER TO postgres;

--
-- TOC entry 237 (class 1259 OID 36379)
-- Name: OrderItem_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public."OrderItem" ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public."OrderItem_id_seq"
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 229 (class 1259 OID 36304)
-- Name: Order_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public."Order" ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public."Order_id_seq"
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 220 (class 1259 OID 36199)
-- Name: Product; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Product" (
    id integer NOT NULL,
    sku character varying(50) NOT NULL,
    name character varying(255) NOT NULL,
    category character varying(100) NOT NULL,
    shelf_life_days integer NOT NULL,
    min_stock integer DEFAULT 0 NOT NULL,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT "Product_min_stock_check" CHECK ((min_stock >= 0)),
    CONSTRAINT "Product_shelf_life_days_check" CHECK ((shelf_life_days > 0))
);


ALTER TABLE public."Product" OWNER TO postgres;

--
-- TOC entry 219 (class 1259 OID 36198)
-- Name: Product_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public."Product" ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public."Product_id_seq"
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 236 (class 1259 OID 36360)
-- Name: PurchaseRecommendation; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."PurchaseRecommendation" (
    id integer NOT NULL,
    product_id integer NOT NULL,
    recommended_qty integer NOT NULL,
    order_date date NOT NULL,
    is_approved boolean DEFAULT false NOT NULL,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT "PurchaseRecommendation_recommended_qty_check" CHECK ((recommended_qty > 0))
);


ALTER TABLE public."PurchaseRecommendation" OWNER TO postgres;

--
-- TOC entry 235 (class 1259 OID 36359)
-- Name: PurchaseRecommendation_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public."PurchaseRecommendation" ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public."PurchaseRecommendation_id_seq"
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 232 (class 1259 OID 36325)
-- Name: SalesHistory; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."SalesHistory" (
    id integer NOT NULL,
    product_id integer NOT NULL,
    sale_date date NOT NULL,
    quantity integer NOT NULL,
    CONSTRAINT "SalesHistory_quantity_check" CHECK ((quantity > 0))
);


ALTER TABLE public."SalesHistory" OWNER TO postgres;

--
-- TOC entry 231 (class 1259 OID 36324)
-- Name: SalesHistory_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public."SalesHistory" ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public."SalesHistory_id_seq"
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 224 (class 1259 OID 36238)
-- Name: StorageLocation; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."StorageLocation" (
    id integer NOT NULL,
    zone character varying(50) NOT NULL,
    rack character varying(50) NOT NULL,
    cell character varying(50) NOT NULL,
    capacity integer NOT NULL,
    CONSTRAINT "StorageLocation_capacity_check" CHECK ((capacity > 0))
);


ALTER TABLE public."StorageLocation" OWNER TO postgres;

--
-- TOC entry 223 (class 1259 OID 36237)
-- Name: StorageLocation_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public."StorageLocation" ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public."StorageLocation_id_seq"
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 226 (class 1259 OID 36252)
-- Name: Supplier; Type: TABLE; Schema: public; Owner: postgres
--

CREATE TABLE public."Supplier" (
    id integer NOT NULL,
    name character varying(255) NOT NULL,
    contact_info text NOT NULL,
    lead_time_days integer NOT NULL,
    created_at timestamp with time zone DEFAULT CURRENT_TIMESTAMP NOT NULL,
    CONSTRAINT "Supplier_lead_time_days_check" CHECK ((lead_time_days > 0))
);


ALTER TABLE public."Supplier" OWNER TO postgres;

--
-- TOC entry 225 (class 1259 OID 36251)
-- Name: Supplier_id_seq; Type: SEQUENCE; Schema: public; Owner: postgres
--

ALTER TABLE public."Supplier" ALTER COLUMN id ADD GENERATED ALWAYS AS IDENTITY (
    SEQUENCE NAME public."Supplier_id_seq"
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1
);


--
-- TOC entry 4840 (class 2606 OID 36236)
-- Name: Admin Admin_email_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Admin"
    ADD CONSTRAINT "Admin_email_key" UNIQUE (email);


--
-- TOC entry 4842 (class 2606 OID 36234)
-- Name: Admin Admin_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Admin"
    ADD CONSTRAINT "Admin_pkey" PRIMARY KEY (id);


--
-- TOC entry 4850 (class 2606 OID 36288)
-- Name: Batch Batch_batch_number_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Batch"
    ADD CONSTRAINT "Batch_batch_number_key" UNIQUE (batch_number);


--
-- TOC entry 4852 (class 2606 OID 36286)
-- Name: Batch Batch_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Batch"
    ADD CONSTRAINT "Batch_pkey" PRIMARY KEY (id);


--
-- TOC entry 4861 (class 2606 OID 36353)
-- Name: Forecast Forecast_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Forecast"
    ADD CONSTRAINT "Forecast_pkey" PRIMARY KEY (id);


--
-- TOC entry 4870 (class 2606 OID 36418)
-- Name: InventoryTransaction InventoryTransaction_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."InventoryTransaction"
    ADD CONSTRAINT "InventoryTransaction_pkey" PRIMARY KEY (id);


--
-- TOC entry 4866 (class 2606 OID 36391)
-- Name: OrderItem OrderItem_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."OrderItem"
    ADD CONSTRAINT "OrderItem_pkey" PRIMARY KEY (id);


--
-- TOC entry 4856 (class 2606 OID 36318)
-- Name: Order Order_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Order"
    ADD CONSTRAINT "Order_pkey" PRIMARY KEY (id);


--
-- TOC entry 4836 (class 2606 OID 36214)
-- Name: Product Product_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Product"
    ADD CONSTRAINT "Product_pkey" PRIMARY KEY (id);


--
-- TOC entry 4838 (class 2606 OID 36216)
-- Name: Product Product_sku_key; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Product"
    ADD CONSTRAINT "Product_sku_key" UNIQUE (sku);


--
-- TOC entry 4864 (class 2606 OID 36373)
-- Name: PurchaseRecommendation PurchaseRecommendation_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."PurchaseRecommendation"
    ADD CONSTRAINT "PurchaseRecommendation_pkey" PRIMARY KEY (id);


--
-- TOC entry 4858 (class 2606 OID 36334)
-- Name: SalesHistory SalesHistory_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."SalesHistory"
    ADD CONSTRAINT "SalesHistory_pkey" PRIMARY KEY (id);


--
-- TOC entry 4844 (class 2606 OID 36248)
-- Name: StorageLocation StorageLocation_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."StorageLocation"
    ADD CONSTRAINT "StorageLocation_pkey" PRIMARY KEY (id);


--
-- TOC entry 4848 (class 2606 OID 36265)
-- Name: Supplier Supplier_pkey; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Supplier"
    ADD CONSTRAINT "Supplier_pkey" PRIMARY KEY (id);


--
-- TOC entry 4868 (class 2606 OID 36393)
-- Name: OrderItem uq_order_product; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."OrderItem"
    ADD CONSTRAINT uq_order_product UNIQUE (order_id, product_id);


--
-- TOC entry 4846 (class 2606 OID 36250)
-- Name: StorageLocation uq_storage_address; Type: CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."StorageLocation"
    ADD CONSTRAINT uq_storage_address UNIQUE (zone, rack, cell);


--
-- TOC entry 4853 (class 1259 OID 36429)
-- Name: idx_batch_fefo; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_batch_fefo ON public."Batch" USING btree (product_id, expiry_date) WHERE ((status)::text = 'На хранении'::text);


--
-- TOC entry 4854 (class 1259 OID 36430)
-- Name: idx_batch_status; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_batch_status ON public."Batch" USING btree (status);


--
-- TOC entry 4862 (class 1259 OID 36432)
-- Name: idx_forecast_product_date; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_forecast_product_date ON public."Forecast" USING btree (product_id, target_date);


--
-- TOC entry 4871 (class 1259 OID 36433)
-- Name: idx_inv_tx_date; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_inv_tx_date ON public."InventoryTransaction" USING btree (transaction_date);


--
-- TOC entry 4859 (class 1259 OID 36431)
-- Name: idx_sales_history_product_date; Type: INDEX; Schema: public; Owner: postgres
--

CREATE INDEX idx_sales_history_product_date ON public."SalesHistory" USING btree (product_id, sale_date);


--
-- TOC entry 4872 (class 2606 OID 36299)
-- Name: Batch Batch_location_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Batch"
    ADD CONSTRAINT "Batch_location_id_fkey" FOREIGN KEY (location_id) REFERENCES public."StorageLocation"(id) ON DELETE RESTRICT;


--
-- TOC entry 4873 (class 2606 OID 36289)
-- Name: Batch Batch_product_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Batch"
    ADD CONSTRAINT "Batch_product_id_fkey" FOREIGN KEY (product_id) REFERENCES public."Product"(id) ON DELETE RESTRICT;


--
-- TOC entry 4874 (class 2606 OID 36294)
-- Name: Batch Batch_supplier_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Batch"
    ADD CONSTRAINT "Batch_supplier_id_fkey" FOREIGN KEY (supplier_id) REFERENCES public."Supplier"(id) ON DELETE RESTRICT;


--
-- TOC entry 4877 (class 2606 OID 36354)
-- Name: Forecast Forecast_product_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Forecast"
    ADD CONSTRAINT "Forecast_product_id_fkey" FOREIGN KEY (product_id) REFERENCES public."Product"(id) ON DELETE CASCADE;


--
-- TOC entry 4881 (class 2606 OID 36419)
-- Name: InventoryTransaction InventoryTransaction_batch_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."InventoryTransaction"
    ADD CONSTRAINT "InventoryTransaction_batch_id_fkey" FOREIGN KEY (batch_id) REFERENCES public."Batch"(id) ON DELETE RESTRICT;


--
-- TOC entry 4882 (class 2606 OID 36424)
-- Name: InventoryTransaction InventoryTransaction_user_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."InventoryTransaction"
    ADD CONSTRAINT "InventoryTransaction_user_id_fkey" FOREIGN KEY (user_id) REFERENCES public."Admin"(id) ON DELETE RESTRICT;


--
-- TOC entry 4879 (class 2606 OID 36394)
-- Name: OrderItem OrderItem_order_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."OrderItem"
    ADD CONSTRAINT "OrderItem_order_id_fkey" FOREIGN KEY (order_id) REFERENCES public."Order"(id) ON DELETE CASCADE;


--
-- TOC entry 4880 (class 2606 OID 36399)
-- Name: OrderItem OrderItem_product_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."OrderItem"
    ADD CONSTRAINT "OrderItem_product_id_fkey" FOREIGN KEY (product_id) REFERENCES public."Product"(id) ON DELETE RESTRICT;


--
-- TOC entry 4875 (class 2606 OID 36319)
-- Name: Order Order_created_by_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."Order"
    ADD CONSTRAINT "Order_created_by_fkey" FOREIGN KEY (created_by) REFERENCES public."Admin"(id) ON DELETE RESTRICT;


--
-- TOC entry 4878 (class 2606 OID 36374)
-- Name: PurchaseRecommendation PurchaseRecommendation_product_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."PurchaseRecommendation"
    ADD CONSTRAINT "PurchaseRecommendation_product_id_fkey" FOREIGN KEY (product_id) REFERENCES public."Product"(id) ON DELETE CASCADE;


--
-- TOC entry 4876 (class 2606 OID 36335)
-- Name: SalesHistory SalesHistory_product_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: postgres
--

ALTER TABLE ONLY public."SalesHistory"
    ADD CONSTRAINT "SalesHistory_product_id_fkey" FOREIGN KEY (product_id) REFERENCES public."Product"(id) ON DELETE RESTRICT;


-- Completed on 2026-11-28 23:58:24

--
-- PostgreSQL database dump complete
--

\unrestrict USbWKM7PWbIkzTntDbNtUnrG8fJ4PRuFZ5U2fbX3gLSNwq45RbB3sMQ5lLfxiJr

