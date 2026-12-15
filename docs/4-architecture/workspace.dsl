workspace "Used Textbook Marketplace" "Campus marketplace for university students to buy and sell used textbooks." {

    model {
        buyer = person "Buyer" "Browses listings, buys textbooks, confirms handover, or cancels purchases"
        seller = person "Seller" "Publishes listings for used textbooks and cancels unsold listings"

        marketplace = softwareSystem "Used Textbook Marketplace" "Campus web system for buying and selling used textbooks" {
            webApp = container "Web App" "Browser interface for buyers and sellers; holds no business rules" "HTML, JavaScript" "Browser"
            api = container "API" "Enforces business rules, Listing state machine, and payment coordination" "Python"
            database = container "Database" "Stores students, textbooks, courses, listings, and payments" "SQLite" "Database"
        }

        paymentProvider = softwareSystem "Payment Provider" "Charges buyer payments and processes refunds" "External"

        buyer -> webApp "Browses listings, buys textbooks, and manages purchases with"
        seller -> webApp "Publishes and cancels listings with"
        webApp -> api "Calls" "JSON/HTTP"
        api -> database "Reads and writes listings and payments in" "SQL"
        api -> paymentProvider "Requests charges and refunds from" "HTTPS"
    }

    views {
        systemContext marketplace "context" {
            include *
            autolayout tb
        }
        container marketplace "containers" {
            include *
            autolayout tb
        }
        styles {
            element "Person" {
                shape Person
                background #08427b
                color #ffffff
            }
            element "Software System" {
                background #1168bd
                color #ffffff
            }
            element "External" {
                background #8a8a8a
                color #ffffff
            }
            element "Container" {
                background #438dd5
                color #ffffff
            }
            element "Database" {
                shape Cylinder
            }
            element "Browser" {
                shape WebBrowser
            }
        }
    }
}
