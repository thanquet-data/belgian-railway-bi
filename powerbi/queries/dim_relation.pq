let
    Source = PostgreSQL.Database("127.0.0.1:5432", "railway_bi", [CreateNavigationProperties = false]),
    Mart = Source{[Schema = "analytics_marts", Item = "dim_relation"]}[Data],
    Columns = {
        {"relation_key", type text},
        {"train_serv", type text},
        {"relation", type text},
        {"relation_direction", type text},
        {"direction_missing", type logical}
    },
    Selected = Table.SelectColumns(Mart, List.Transform(Columns, each _{0})),
    Typed = Table.TransformColumnTypes(Selected, Columns)
in
    Typed
