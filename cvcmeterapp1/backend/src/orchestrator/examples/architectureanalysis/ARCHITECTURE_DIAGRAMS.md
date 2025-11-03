# CVC Meter App - Architecture PlantUML Diagrams

## 1. HEXAGONAL ARCHITECTURE OVERVIEW

```plantuml
@startuml hexagonal_architecture
!theme plain
skinparam backgroundColor #F5F5F5

rectangle "EXTERNAL SYSTEMS" {
    component "CSV Files" as csv_files
    component "REST APIs" as rest_apis
    component "Kafka" as kafka
}

rectangle "ADAPTERS (Inbound)" {
    component "PowerReadingCSVAdapter" as csv_adapter
    component "VIReadingCSVAdapter" as vi_adapter
    component "REST Adapter (future)" as rest_adapter
    component "Kafka Adapter (future)" as kafka_adapter
}

rectangle "PORTS (Interfaces)" {
    component "PowerReadingInputPort" as power_port
    component "VIReadingInputPort" as vi_port
    component "Output Ports (future)" as output_ports
}

rectangle "HEXAGON: hexagon_readings" {
    rectangle "Application Layer" {
        component "ImportPowerReadingsHandler" as handler
        component "PowerReadingMapper" as mapper
        component "PowerReadingDTO" as dto
    }

    rectangle "Domain Layer" {
        component "PowerReading (model)" as power_model
        component "VIReadings (model)" as vi_model
    }
}

rectangle "INFRASTRUCTURE" {
    component "Settings" as settings
    component "Logging" as logging
    component "Config" as config
}

rectangle "ORCHESTRATOR" {
    component "CompositionRoot" as root
    component "DependencyInjection" as di
}

csv_files --> csv_adapter
rest_apis --> rest_adapter
kafka --> kafka_adapter

csv_adapter -.implements.-> power_port
vi_adapter -.implements.-> vi_port
rest_adapter -.implements.-> power_port
kafka_adapter -.implements.-> power_port

power_port --> handler
vi_port --> handler

handler --> mapper
mapper --> power_model
mapper --> dto

root --> csv_adapter
root --> handler
root --> settings
root --> logging

di -.provides.-> handler
di -.provides.-> csv_adapter

@enduml
```

---

## 2. COMPONENT DIAGRAM - DETAILED ARCHITECTURE

```plantuml
@startuml component_diagram
!theme plain
skinparam backgroundColor #F5F5F5

package "External Sources" {
    component "CSV File\n(perfil1-test.csv)" as csv_file
    component "REST API\n(future)" as rest_api
    component "Kafka Topic\n(future)" as kafka_topic
}

package "Adapter Layer" {
    component "PowerReadingCSVAdapter" as csv_adapter {
        port "file I/O" as csv_io
        port "stream" as csv_stream
    }
    component "VIReadingCSVAdapter" as vi_adapter
    component "Future Adapters" as future_adapters
}

package "Port Layer" {
    component "PowerReadingInputPort\n(ABC)" as power_input_port {
        port "receive_reading()" as recv_single
        port "receive_batch(limit)" as recv_batch
        port "connect()" as connect
        port "disconnect()" as disconnect
    }
    component "VIReadingInputPort\n(ABC)" as vi_input_port
    component "Future Output Ports" as future_ports
}

package "Hexagon: hexagon_readings" {
    package "Application Layer" {
        component "ImportPowerReadingsHandler" as handler {
            port "handle(command)" as handle_port
            port "dependency: InputPort" as handler_dep
        }
        component "PowerReadingMapper" as mapper {
            port "to_dto(domain)" as to_dto
            port "to_domain(dto)" as to_domain
        }
        component "DTO Objects" as dtos {
            component "PowerReadingDTO" as power_dto
        }
    }

    package "Domain Layer" {
        component "Domain Models" as models {
            component "PowerReading" as power_reading
            component "VIReadings" as vi_reading
        }
    }
}

package "Infrastructure Layer" {
    component "Settings\n(config/settings.py)" as settings {
        port "get_settings()" as get_settings
    }
    component "Logging Setup\n(logging/setup.py)" as log_setup {
        port "setup_logging()" as setup_log
    }
    component "Configuration" as infra_config
}

package "Orchestrator Layer" {
    component "CompositionRoot\n(composition_root.py)" as root {
        port "bootstrap_app()" as bootstrap
    }
    component "DependencyInjection\n(dependency_injection.py)" as di {
        port "create_adapter()" as create_adapter
        port "create_handler()" as create_handler
    }
}

csv_file -.-> csv_adapter
rest_api -.-> future_adapters
kafka_topic -.-> future_adapters

csv_adapter -down- power_input_port
vi_adapter -down- vi_input_port

csv_io -up-> csv_file
csv_stream -right-> power_input_port

power_input_port --> handler_dep
handler --> mapper
mapper --> power_reading
mapper --> power_dto

settings --> infra_config
log_setup --> infra_config

root --> csv_adapter
root --> handler
root --> settings
root --> log_setup

di -.-> csv_adapter
di -.-> handler

@enduml
```

---

## 3. CLASS DIAGRAM - CORE CLASSES & RELATIONSHIPS

```plantuml
@startuml class_diagram
!theme plain
skinparam backgroundColor #F5F5F5

abstract class PowerReadingInputPort {
    {abstract} +receive_reading(): Optional[PowerReading]
    {abstract} +receive_batch(limit: int): list[PowerReading]
    {abstract} +connect(): None
    {abstract} +disconnect(): None
}

exception PowerReadingReceiveError

class PowerReadingCSVAdapter {
    -file_path: str
    -encoding: str
    -timeout: float
    -_reader: Optional[DictReader]
    -_file_handle: Optional[TextIO]

    +__init__(file_path, encoding, timeout)
    +connect()
    +disconnect()
    +receive_reading(): Optional[PowerReading]
    +receive_batch(limit): list[PowerReading]
    -_parse_row(row): Optional[PowerReading]
}

class PowerReading {
    +sr: int
    +timestamp: datetime
    +profile: str
    +p_imported: float
    +q_imported: float
    +p_exported: float
    +q_exported: float
}

class PowerReadingDTO {
    +sr: int
    +timestamp: str
    +profile: str
    +p_imported: float
    +q_imported: float
    +p_exported: float
    +q_exported: float
}

class ImportPowerReadingsCommand {
    +file_path: str
    +batch_size: int = 100
    +verbose: bool = False
    +max_readings: Optional[int] = None
}

class ImportPowerReadingsResult {
    +total_readings: int
    +successful_readings: int
    +failed_readings: int
    +errors: list[str]
    +is_success: bool
}

class ImportPowerReadingsHandler {
    -input_port: PowerReadingInputPort
    -mapper: PowerReadingMapper

    +__init__(input_port: PowerReadingInputPort)
    +handle(command: ImportPowerReadingsCommand): ImportPowerReadingsResult
    -_import_in_batches(command, result): None
    -_process_reading(dto: PowerReadingDTO): None
    +import_single_reads(command): ImportPowerReadingsResult
}

class PowerReadingMapper {
    +to_dto(domain: PowerReading): PowerReadingDTO
    +to_domain(dto: PowerReadingDTO): PowerReading
    +batch_to_dto(batch: list[PowerReading]): list[PowerReadingDTO]
    +batch_to_domain(batch: list[PowerReadingDTO]): list[PowerReading]
}

class Settings {
    +app_name: str
    +debug: bool
    +log_level: str
    +database_url: str
    +redis_url: str

    {static} +get_settings(): Settings
}

PowerReadingCSVAdapter --|> PowerReadingInputPort
PowerReadingCSVAdapter ..> PowerReading : creates
PowerReadingCSVAdapter ..> PowerReadingReceiveError : throws

PowerReadingInputPort --> PowerReading
PowerReadingInputPort ..> PowerReadingReceiveError

ImportPowerReadingsHandler --> PowerReadingInputPort : depends on
ImportPowerReadingsHandler --> ImportPowerReadingsCommand : consumes
ImportPowerReadingsHandler --> ImportPowerReadingsResult : produces
ImportPowerReadingsHandler --> PowerReadingMapper : uses

PowerReadingMapper --> PowerReading : converts
PowerReadingMapper --> PowerReadingDTO : converts

@enduml
```

---

## 4. SEQUENCE DIAGRAM - EXECUTION FLOW

```plantuml
@startuml sequence_diagram
!theme plain
skinparam backgroundColor #F5F5F5

participant User
participant Main
participant DI as "Dependency\nInjection"
participant Adapter as "PowerReadingCSV\nAdapter"
participant Handler as "ImportPowerReadings\nHandler"
participant Mapper as "PowerReading\nMapper"
participant Result as "Result\nObject"

User -> Main: Run example_import_power_readings.py
Main -> Main: Load sys.path and imports

Main -> DI: Create adapter\nPowerReadingCSVAdapter(file_path)
DI --> Adapter: new instance
Adapter --> DI: return adapter

Main -> DI: Create handler\nImportPowerReadingsHandler(adapter)
DI --> Handler: new instance with dependency
Handler --> DI: return handler

Main -> Main: Create command\nImportPowerReadingsCommand(...)
Main --> Main: command ready

Main -> Handler: handle(command)
activate Handler

Handler -> Adapter: connect()
Adapter -> Adapter: open CSV file
Adapter -> Adapter: create DictReader
Adapter --> Handler: ready

loop until stream exhausted

Handler -> Adapter: receive_batch(limit=500)
Adapter -> Adapter: read up to 500 rows
Adapter -> Adapter: parse each row\nto PowerReading
Adapter --> Handler: list[PowerReading]

alt batch is empty
    Handler -> Handler: break (stream exhausted)
else batch has data

    loop for each reading in batch

        Handler -> Mapper: to_dto(reading)
        Mapper -> Mapper: convert PowerReading\nto PowerReadingDTO
        Mapper --> Handler: PowerReadingDTO

        Handler -> Handler: _process_reading(dto)
        Note right of Handler: extensible:\nvalidate, persist, etc.

        alt success
            Handler -> Result: successful_readings += 1
        else error
            Handler -> Result: failed_readings += 1
            Handler -> Result: errors.append(error)
        end

        Handler -> Result: total_readings += 1

    end

end

end

Handler -> Adapter: disconnect()
Adapter -> Adapter: close CSV file
Adapter --> Handler: ready

Handler --> Result: return ImportPowerReadingsResult
Result --> Handler: result

deactivate Handler
Handler --> Main: result

Main -> Main: Print result.total_readings
Main -> Main: Print result.successful_readings
Main -> Main: Print result.failed_readings
Main -> Main: Print result.errors[:10]

Main -> User: Exit with status

@enduml
```

---

## 5. PACKAGE DIAGRAM - LAYERED ARCHITECTURE

```plantuml
@startuml package_diagram
!theme plain
skinparam backgroundColor #F5F5F5

package "orchestrator" {
    package "examples" {
        file "example_import_power_readings.py"
    }

    file "composition_root.py"
    file "dependency_injection.py"
}

package "adapters" {
    package "inbound" {
        file "power_reading_csv_adapter.py"
        file "vi_reading_csv_adapter.py"
    }
}

package "ports" {
    package "inbound" {
        file "power_reading_input_port.py"
        file "vi_reading_input_port.py"
    }

    file "models.py"

    package "docs" {
        file "PORTS_SPECIFICATION.md"
    }
}

package "hexagon_readings" {
    package "application" {
        package "use_cases" {
            package "handlers" {
                file "import_power_readings_handler.py"
            }

            package "commands" {
                file "import_power_readings_command.py"
            }

            package "queries" {
            }
        }

        package "mappers" {
            file "power_reading_mapper.py"
        }

        package "dto" {
            file "power_reading_dto.py"
        }

        package "testsourcefiles" {
            file "perfil1-test.csv"
            file "perfil2-test.csv"
        }
    }

    package "domain" {
    }

    file "USE_CASE_IMPORT_POWER_READINGS.md"
}

package "hexagon_metering" {
    note as N1
        Planned hexagon for
        metering operations
    end note
}

package "infrastructure" {
    package "config" {
        file "settings.py"
    }

    package "logging" {
        file "setup.py"
    }

    package "migrations" {
    }
}

example_import_power_readings.py --> composition_root.py
example_import_power_readings.py --> power_reading_csv_adapter.py
example_import_power_readings.py --> import_power_readings_handler.py
example_import_power_readings.py --> import_power_readings_command.py

composition_root.py --> settings.py
composition_root.py --> "setup.py"

power_reading_csv_adapter.py -.implements.-> power_reading_input_port.py
vi_reading_csv_adapter.py -.implements.-> vi_reading_input_port.py

import_power_readings_handler.py --> power_reading_input_port.py
import_power_readings_handler.py --> power_reading_mapper.py
import_power_readings_handler.py --> power_reading_dto.py

power_reading_mapper.py --> models.py
power_reading_mapper.py --> power_reading_dto.py

@enduml
```

---

## 6. DEPLOYMENT DIAGRAM - RUNTIME VIEW

```plantuml
@startuml deployment_diagram
!theme plain
skinparam backgroundColor #F5F5F5

node "Development Environment" {
    artifact "example_import_power_readings.py" as app
    artifact "perfil1-test.csv" as csv
    artifact "Python 3.13+" as python
}

node "Application Process" {
    component "Orchestrator" as orch {
        component "CompositionRoot" as root
        component "DependencyInjection" as di
    }

    component "Infrastructure" as infra {
        component "Settings" as settings
        component "Logging" as logging
    }

    component "Hexagon: hexagon_readings" as hex_readings {
        component "ImportPowerReadingsHandler" as handler
        component "PowerReadingMapper" as mapper
    }

    component "Ports" as ports {
        component "PowerReadingInputPort" as port
    }

    component "Adapters" as adapters {
        component "PowerReadingCSVAdapter" as adapter
    }
}

node "External Resources" {
    artifact "CSV File\nSystem" as csv_file
    artifact "Database\n(future)" as db
}

app --> python
app --> orch
app --> csv

orch --> hex_readings
orch --> infra

handler --> mapper
handler --> ports
ports --> adapters
adapters --> csv_file
adapters --> csv

infra --> settings
infra --> logging

mapper --> handler

csv_file -.-> csv

db -.-> adapters : (future: output port)

@enduml
```

---

## 7. DATA FLOW DIAGRAM - POWER READINGS IMPORT

```plantuml
@startuml data_flow_diagram
!theme plain
skinparam backgroundColor #F5F5F5

actor User

cloud "CSV File Source" {
    file "CSV: sr,time,profile,P-imported,..." as csv_data
}

rectangle "Processing" {
    process "1. Open CSV" as open_csv
    process "2. Read Batch" as read_batch
    process "3. Parse Rows" as parse_rows
    process "4. Map to DTO" as map_dto
    process "5. Process Reading" as process_reading
    process "6. Collect Stats" as collect_stats
    process "7. Close CSV" as close_csv
}

datastore "PowerReading Objects" {
    database "Memory Buffer" as buffer
}

datastore "Results" {
    database "Result Statistics" as stats
}

User --> csv_data
csv_data --> open_csv
open_csv --> read_batch
read_batch --> parse_rows
parse_rows --> buffer
buffer --> map_dto
map_dto --> buffer
buffer --> process_reading
process_reading --> collect_stats
collect_stats --> stats
buffer --> close_csv
close_csv --> User

@enduml
```

---

## 8. STATE DIAGRAM - ADAPTER LIFECYCLE

```plantuml
@startuml state_diagram
!theme plain
skinparam backgroundColor #F5F5F5

[*] --> Idle

Idle --> Connecting : connect()
Connecting --> Connected : file opened\nreader initialized
Connected --> Idle : disconnect()
Idle --> [*]

Connected --> Reading : receive_reading()\nreceive_batch()
Reading --> Reading : next row available
Reading --> StreamEnd : EOF reached
StreamEnd --> Connected : internal state
Connected --> Disconnecting : disconnect()
Disconnecting --> Idle : file closed

Note right of Idle
    Adapter created
    Not yet connected to CSV
end note

Note right of Connected
    CSV file open
    Ready for reads
end note

Note right of Reading
    Consuming stream
    Parsing rows
end note

Note right of StreamEnd
    All data consumed
    Returns empty/None
end note

@enduml
```

---

## 9. ER DIAGRAM - DATA MODEL

```plantuml
@startuml entity_diagram
!theme plain
skinparam backgroundColor #F5F5F5

entity PowerReading {
    *sr: INTEGER (sequence record)
    --
    timestamp: DATETIME
    profile: VARCHAR(255)
    p_imported: DECIMAL(12,6)
    q_imported: DECIMAL(12,6)
    p_exported: DECIMAL(12,6)
    q_exported: DECIMAL(12,6)
}

entity VIReadings {
    *sr: INTEGER
    --
    timestamp: DATETIME
    profile: VARCHAR(255)
    v1: DECIMAL(8,3)
    v2: DECIMAL(8,3)
    v3: DECIMAL(8,3)
    i: DECIMAL(8,3)
    i1: DECIMAL(8,3)
    i2: DECIMAL(8,3)
    i3: DECIMAL(8,3)
    fp: DECIMAL(4,3)
}

entity ImportStatistics {
    *id: UUID
    --
    total_readings: INTEGER
    successful_readings: INTEGER
    failed_readings: INTEGER
    errors: TEXT[]
    is_success: BOOLEAN
    created_at: TIMESTAMP
}

PowerReading }o--|| ImportStatistics
VIReadings }o--|| ImportStatistics

@enduml
```

---

## 10. INTERACTION DIAGRAM - ERROR HANDLING FLOW

```plantuml
@startuml interaction_diagram
!theme plain
skinparam backgroundColor #F5F5F5

participant Handler
participant Adapter
participant Mapper
participant Logger

Handler -> Adapter: connect()
activate Adapter
Adapter -> Adapter: validate file exists
alt file not found
    Adapter -> Logger: error("CSV file not found")
    Adapter --> Handler: PowerReadingReceiveError
    Handler -> Logger: error("Cannot connect to adapter")
else file exists
    Adapter --> Handler: ready
end
deactivate Adapter

Handler -> Adapter: receive_batch(limit=500)
activate Adapter
Adapter -> Adapter: read 500 rows
loop for each row
    Adapter -> Adapter: _parse_row(row)
    alt parse error
        Adapter -> Logger: warning("Invalid row format")
        note over Adapter: skip row, continue
    else valid
        Adapter -> Adapter: create PowerReading
    end
end
Adapter --> Handler: list[PowerReading]
deactivate Adapter

Handler -> Handler: process batch
loop for each reading
    Handler -> Mapper: to_dto(reading)
    activate Mapper
    Mapper -> Mapper: validate data
    alt validation failed
        Mapper -> Logger: error("Invalid data")
        Mapper --> Handler: exception
    else valid
        Mapper --> Handler: PowerReadingDTO
    end
    deactivate Mapper

    alt mapping error
        Handler -> Logger: error("Mapping failed for reading")
        Handler -> Handler: failed_readings += 1
    else success
        Handler -> Handler: process_reading(dto)
        Handler -> Handler: successful_readings += 1
    end
end

Handler -> Adapter: disconnect()
activate Adapter
Adapter -> Adapter: close file
Adapter -> Logger: info("CSV adapter disconnected")
Adapter --> Handler: ready
deactivate Adapter

@enduml
```

---

## 11. USE CASE DIAGRAM - SYSTEM ACTORS & USE CASES

```plantuml
@startuml usecase_diagram
!theme plain
skinparam backgroundColor #F5F5F5

left to right direction

actor "Data Analyst" as analyst
actor "System Administrator" as admin
actor "Automated Process" as automation

rectangle "CVC Meter App" {
    usecase "Import Power Readings\nfrom CSV" as UC1
    usecase "Import VI Readings\nfrom CSV" as UC2
    usecase "Query Power Readings\n(future)" as UC3
    usecase "Aggregate Readings\nby Time Period\n(future)" as UC4
    usecase "Export Data\n(future)" as UC5
    usecase "Configure Application\n(future)" as UC6
    usecase "Monitor System\nHealth\n(future)" as UC7

    UC1 -.-> UC3 : extends
    UC2 -.-> UC3 : extends
    UC3 -.-> UC4 : uses
    UC4 -.-> UC5 : uses
}

analyst --> UC1
analyst --> UC3
analyst --> UC4
analyst --> UC5

admin --> UC6
admin --> UC7

automation --> UC1
automation --> UC2

@enduml
```

---

## 12. ACTIVITY DIAGRAM - IMPORT PROCESS WORKFLOW

```plantuml
@startuml activity_diagram
!theme plain
skinparam backgroundColor #F5F5F5

start

:User runs example script;
:Create PowerReadingCSVAdapter;
:Create ImportPowerReadingsHandler;
:Create ImportPowerReadingsCommand;

:Call handler.handle(command);

:Open CSV file;

while (Stream not exhausted?)
    :Read batch from adapter\n(up to batch_size readings);

    if (batch empty?) then (yes)
        break
    else (no)
        :For each reading in batch:;

        while (More readings in batch?)
            :Map PowerReading to DTO;
            :Process reading;

            if (Processing successful?) then (yes)
                :Increment successful count;
            else (no)
                :Increment failed count;
                :Add to errors list;
            endif

            :Move to next reading;
        endwhile
    endif
endwhile

:Close CSV file;
:Return ImportPowerReadingsResult;
:Print results:;
:- total_readings;
:- successful_readings;
:- failed_readings;
:- errors;

if (result.is_success?) then (yes)
    :Exit with code 0;
else (no)
    :Exit with code 1;
endif

stop

@enduml
```

---

## 13. TIMING DIAGRAM - ASYNC EXECUTION

```plantuml
@startuml timing_diagram
!theme plain
skinparam backgroundColor #F5F5F5

robust "Main Coroutine" as main
robust "CSV Adapter" as adapter
robust "Mapper" as mapper
robust "File System" as fs

main is idle
adapter is idle
mapper is idle
fs is idle

main -> adapter : connect()
adapter is busy
fs is busy
@over 50 : Open CSV
fs is idle
adapter is idle

main is busy
main -> adapter : receive_batch(500)
adapter is busy
fs is busy
@over 200 : Read 500 rows
@over 100 : Parse rows

adapter --> main : list[PowerReading]
adapter is idle
fs is idle

main is busy
@over 300 : Map & process\n500 readings
mapper is busy
@over 50 : to_dto x500
mapper is idle

main -> adapter : receive_batch(500)
adapter is busy
fs is busy
@over 200 : Read next batch
@over 100 : Parse rows

adapter --> main : list[PowerReading]

@over 300 : Process batch
@over 10 : EOF reached
mapper is busy
mapper is idle

main -> adapter : disconnect()
adapter is busy
fs is busy
@over 50 : Close file
adapter is idle
fs is idle

main is idle

@enduml
```

---

## 14. ROBUSTNESS DIAGRAM - ERROR RECOVERY

```plantuml
@startuml robustness_diagram
!theme plain
skinparam backgroundColor #F5F5F5

robustness "Import Power Readings" {
    boundary "CSV File" as boundary_csv
    control "ImportPowerReadingsHandler" as control_handler
    entity "PowerReadingDTO" as entity_dto
    entity "ImportPowerReadingsResult" as entity_result
}

boundary_csv -> control_handler : read_batch()

alt Stream Error
    control_handler -> entity_result : log_error()
    entity_result -> entity_result : failed_readings++
    control_handler -> control_handler : continue
else Parse Error
    control_handler -> entity_result : log_error()
    entity_result -> entity_result : failed_readings++
    control_handler -> control_handler : continue
else Mapping Error
    control_handler -> entity_dto : map_failed()
    entity_dto -> entity_result : log_error()
    entity_result -> entity_result : failed_readings++
    control_handler -> control_handler : continue
else Processing Error
    control_handler -> entity_result : log_error()
    entity_result -> entity_result : failed_readings++
    control_handler -> control_handler : continue
else Success
    control_handler -> entity_dto : valid_dto
    entity_dto -> control_handler : process_success()
    control_handler -> entity_result : successful_readings++
end

@enduml
```

---

## 15. MATRIX DIAGRAM - COMPONENT TRACEABILITY

```plantuml
@startuml matrix_diagram
!theme plain
skinparam backgroundColor #F5F5F5

matrix "Architecture Components Traceability" {
    {example_import_power_readings, composition_root, power_reading_csv_adapter, import_power_readings_handler, power_reading_mapper, power_reading_input_port, power_reading_dto, power_reading_model}

    example_import_power_readings --> {composition_root, power_reading_csv_adapter, import_power_readings_handler}
    composition_root --> {power_reading_csv_adapter, import_power_readings_handler}
    power_reading_csv_adapter --> {power_reading_input_port, power_reading_model}
    import_power_readings_handler --> {power_reading_input_port, power_reading_mapper, power_reading_dto}
    power_reading_mapper --> {power_reading_model, power_reading_dto}
    power_reading_input_port --> {power_reading_model}
    power_reading_dto --> {}
    power_reading_model --> {}
}

@enduml
```

