---
title: Inject Dependencies via Constructor Defaults
tags: couple, dependency-injection, testability, constructor
---

## Inject Dependencies via Constructor Defaults

Inject a collaborator through the constructor so tests can supply a fake without stubbing a global.

**Before (hard-coded dependency buried inside the method):**

```ruby
class WeatherService
  def forecast(city)
    # Locked to HTTPClient — tests must hit the network or stub a global
    client = HTTPClient.new
    response = client.get("https://api.weather.example.com/v1/forecast?city=#{city}")
    JSON.parse(response.body)
  end
end
```

Use the following default only when it is safe to create the client at
service initialization and reuse it across forecasts. To preserve one new
client per forecast, inject a factory defaulting to `-> { HTTPClient.new }`
and call it inside `forecast` at the original construction point.

**Alternative (one client per service):**

```ruby
class WeatherService
  def initialize(client: HTTPClient.new)
    @client = client
  end

  def forecast(city)
    response = @client.get("https://api.weather.example.com/v1/forecast?city=#{city}")
    JSON.parse(response.body)
  end
end

# Test usage — no monkey-patching, no network
fake_client = instance_double(HTTPClient)
allow(fake_client).to receive(:get).and_return(
  OpenStruct.new(body: '{"celsius": 22, "condition": "sunny"}')
)
service = WeatherService.new(client: fake_client)
result = service.forecast("London")
expect(result["celsius"]).to eq(22)
```
